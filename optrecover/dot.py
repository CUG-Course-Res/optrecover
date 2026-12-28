"""Read the straight-line loop bodies emitted for our uint32_t dot products."""
from collections import Counter
from pathlib import Path
import re

from .binary import addressed


def _loops(code):
    """Only accept our compare/jne loops with a branch-free body.

    The backwards jmp from the short-input path to the scalar epilogue is
    not a loop. Do not blindly count all jumps to smaller addresses.
    """
    offsets = {pc: i for i, (pc, _) in enumerate(code)}
    for end, (pc, asm) in enumerate(code):
        jump = re.match(r"jne ([0-9a-f]+)\b", asm)
        if not jump or int(jump[1], 16) >= pc:
            continue
        start = offsets[int(jump[1], 16)]
        if not code[end - 1][1].startswith("cmp "):
            raise ValueError("missing compare")
        if any(op.startswith(("j", "ret", "call")) for _, op in code[start:end]):
            raise ValueError("not a simple loop")
        yield start, end


def _body(instructions):
    """Track each input byte displacement relative to the start of this trip."""
    updates = Counter()
    streams = {}
    regs = {}
    partials = {}

    def load(operand, width):
        match = re.fullmatch(r"(XMMWORD|DWORD) PTR \[(\w+)(?:\+(\w+)\*(\d+))?([+-]0x[\da-f]+)?\]", operand)
        if not match or match[1] != ("XMMWORD" if width == 4 else "DWORD"):
            raise ValueError("unsupported load")
        _, base, index, scale, disp = match.groups()
        step = (index or base, int(scale or 1))
        if streams.setdefault(base, step) != step:
            raise ValueError("inconsistent indexing")
        # The scalar unroll can increment both pointers *before* loads 2..4.
        pos = updates[step[0]] * step[1] + int(disp or "0", 0)
        return [(base, pos + 4 * i) for i in range(width)]

    for ins in instructions:
        op, args = ins.split(" ", 1)
        dst, src, *extra = args.split(",")
        if op in ("mov", "movdqu"):
            regs[dst] = load(src, 4 if op == "movdqu" else 1)
        elif op == "add" and src.startswith("0x"):
            updates[dst] += int(src, 0)
        elif op == "imul":
            regs[dst] = [(regs[dst][0], load(src, 1)[0])]
        elif op == "psrlq" and int(src, 0) == 32:
            x = regs[dst]
            regs[dst] = [x[1], None, x[3], None]
        elif op == "pmuludq":
            # Two even-lane 32 x 32 -> 64 products; high halves can't be
            # consumed as low 32-bit products. Mark those lanes unavailable.
            x, y = regs[dst], regs[src]
            regs[dst] = [(x[0], y[0]), None, (x[2], y[2]), None]
        elif op == "pshufd":
            control = int(extra[0], 0)
            regs[dst] = [regs[src][(control >> shift) & 3] for shift in (0, 2, 4, 6)]
        elif op == "punpckldq":
            x, y = regs[dst], regs[src]
            regs[dst] = [x[0], y[0], x[1], y[1]]
        elif op in ("paddd", "add"):
            if dst in partials or dst in regs or len(regs[src]) != (4 if op == "paddd" else 1):
                raise ValueError("unexpected accumulator")
            partials[dst] = regs[src]
        else:
            raise ValueError("unsupported loop instruction: " + ins)

    strides = {updates[reg] * scale for reg, scale in streams.values()}
    if len(streams) != 2 or len(strides) != 1 or not partials:
        raise ValueError("expected two equally advancing streams")
    stride = strides.pop()
    positions = {}
    for reg, products in partials.items():
        positions[reg] = []
        for product in products:
            if not product or not all(product) or any(not isinstance(x, tuple) for x in product):
                raise ValueError("unresolved product")
            (a, i), (b, j) = product
            if {a, b} != set(streams) or i != j:
                raise ValueError("operand mismatch")
            positions[reg].append(i)
    offsets = sorted(i for seq in positions.values() for i in seq)
    if stride != 4 * len(offsets) or offsets != list(range(0, stride, 4)):
        raise ValueError("product coverage differs from stride")
    return stride, positions


def _reduction(positions, after):
    """Follow each 32-bit product through the horizontal SSE2 reduction."""
    regs = {dst: [[offset] for offset in offsets] for dst, offsets in positions.items()}
    for asm in after:
        op, operands = asm.split(" ", 1)
        dst, src = operands.split(",")
        if op == "movdqa":
            regs[dst] = regs[src]
        elif op == "psrldq" and int(src, 0) in (4, 8):
            shift = int(src, 0) // 4
            regs[dst] = regs[dst][shift:] + [[]] * shift
        elif op == "paddd":
            regs[dst] = [a + b for a, b in zip(regs[dst], regs[src])]
        elif op == "movd" and dst == "eax":
            return regs[src][0]
        else:
            break
    raise ValueError("horizontal reduction not recognized")


def _recover(code):
    loops = list(_loops(code))
    if not 1 <= len(loops) <= 2:
        raise ValueError("unexpected loop count")
    start, end = loops[0]
    asm = [s for _, s in code]
    stride, positions = _body(asm[start:end - 1])
    n = stride // 4
    after = asm[end + 1:]
    simd = any(len(group) > 1 for group in positions.values())
    kind = "simd" if simd else "unrolled" if n > 1 else "scalar"
    evidence = asm[start:end + 1]
    if simd:
        if sorted(_reduction(positions, after)) != list(range(0, stride, 4)):
            raise ValueError("reduction loses or duplicates lanes")
        evidence.extend(after[:next(i for i, s in enumerate(after) if s.startswith("movd ")) + 1])

    tail_sites = sum(ins.startswith("imul ") for ins in after)
    tail = "none"
    if len(loops) == 2:
        lo, hi = loops[1]
        if _body(asm[lo:hi - 1])[0] != 4:
            raise ValueError("not a scalar tail")
        tail = "scalar_loop"
    elif tail_sites:
        if tail_sites != n - 1 or sum(s.startswith("jae ") for s in after) != tail_sites - 1:
            raise ValueError("unrecognized scalar epilogue")
        tail = "guarded_scalar"
    return {
        "kind": kind, "elements_per_iteration": n, "stride_bytes": stride,
        "accumulators": positions, "tail": tail, "tail_imul_sites": tail_sites,
        "loop_ranges": [[hex(code[i][0]), hex(code[j][0])] for i, j in loops],
        "evidence": evidence,
        "tail_evidence": [s for s in after if s.startswith(("imul ", "jne ", "jae ", "test "))],
    }


def recover(code):
    try:
        return _recover(code)
    except (KeyError, ValueError, IndexError) as exc:
        return {"kind": "unknown", "reason": str(exc)}


def analyze(obj: Path) -> dict:
    cases = {name: recover(code) for name, code in addressed(obj).items()}
    counts = Counter(row["kind"] for row in cases.values())
    kinds = ("scalar", "unrolled", "simd", "unknown")
    return {"functions": cases, "counts": {kind: counts[kind] for kind in kinds}}
