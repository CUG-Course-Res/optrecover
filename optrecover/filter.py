"""Lift straight-line byte filters using affine address and pixel expressions.

The first argument denotes an interior byte, the second is a row stride.
No C source or function name is used to infer the weights.
"""
from collections import Counter
from pathlib import Path
import re

from .binary import functions


def _reg(name):
    # SysV general registers used here; writing eax zero-extends into rax.
    if re.fullmatch(r"[re](?:[abcd]x|si|di)", name):
        return "r" + name[1:]
    if re.fullmatch(r"r(?:[89]|1[0-5])d?", name):
        return name.removesuffix("d")
    raise ValueError(f"unsupported register {name}")


def _linear(expr, regs):
    """Interpret an effective address or lea; preserve negative coefficients."""
    out = Counter()
    for term in expr.replace("-", "+-").split("+"):
        atom, _, scale = term.partition("*")
        if atom.startswith(("0x", "-0x")) and not scale:
            out["offset"] += int(atom, 0)
        else:
            for k, value in regs[_reg(atom)].items():
                out[k] += value * int(scale or "1")
    return out


def recover(ops: list[str]) -> dict:
    regs = {"rdi": Counter(base=1), "rsi": Counter(pitch=1)}
    multiplier = 1
    # Require a single normalisation operation at the very end.
    if ops[-1:] != ["ret"] or not (shift := re.fullmatch(r"shr ([re]ax),(0x[0-9a-f]+|1)", ops[-2])):
        raise ValueError("expected a final logical shift and return")
    count = int(shift[2], 0)
    body = ops[:-2]
    if shift[1] == "rax":
        mul = re.fullmatch(r"imul rax,rax,(0x[0-9a-f]+)", body[-1])
        if not mul or not 0 < (multiplier := int(mul[1], 0)) < 2**31:
            raise ValueError("unsupported scaling operation")
        body = body[:-1]
    if not 0 < count < (32 if shift[1] == "eax" else 64):
        raise ValueError("invalid shift count")

    for line in body:
        if line == "endbr64":
            continue
        op, args = line.split(" ", 1)
        dst, src = args.split(",")
        reg = _reg(dst)
        if op == "mov":
            value = regs[_reg(src)].copy()
        elif op in ("add", "sub"):
            value = regs[reg].copy()
            if op == "add":
                value.update(regs[_reg(src)])
            else:
                value.subtract(regs[_reg(src)])
        elif op == "lea" and src.startswith("[") and src.endswith("]"):
            value = _linear(src[1:-1], regs)
        elif op == "movzx" and (mem := re.fullmatch(r"BYTE PTR \[(.*)\]", src)):
            addr = _linear(mem[1], regs)
            if addr["base"] != 1 or set(addr) - {"base", "pitch", "offset"}:
                raise ValueError(f"not a pixel address: {line}")
            pixel = (addr["pitch"], addr["offset"])
            if max(map(abs, pixel)) > 1:
                raise ValueError("outside supported 3x3 neighbourhood")
            value = Counter({pixel: 1})
        else:
            raise ValueError(f"unsupported operation: {line}")
        if any(isinstance(key, str) for key in value):
            if not dst.startswith("r") or dst.endswith("d") or any(isinstance(k, tuple) for k in value):
                raise ValueError(f"not a full-width address: {line}")
        elif min(value.values()) < 0 or sum(value.values()) * 255 >= 2**32:
            raise ValueError("unmodelled integer wrap")
        regs[reg] = value

    terms = regs["rax"]
    if not terms or any(not isinstance(key, tuple) for key in terms):
        raise ValueError("no pixel formula")
    weights = [[terms[y, x] for x in (-1, 0, 1)] for y in (-1, 0, 1)]
    bound = 255 * sum(terms.values())
    scale = 1 << count
    divisor = (scale + multiplier // 2) // multiplier
    # Bound the complete input range *before* testing the simpler divisor.
    if not divisor or bound > 65535 or bound // divisor > 255:
        raise ValueError("unsupported output range")
    if any((s * multiplier >> count) != s // divisor for s in range(bound + 1)):
        raise ValueError("scaling does not match integer division")
    return dict(weights=weights, divisor=divisor, sum_max=bound,
                multiplier=hex(multiplier), shift=count, evidence=ops)


def analyze(obj: Path) -> dict:
    filters = {name: recover(ops) for name, ops in functions(obj).items()}
    return {"functions": filters}


def replay(result: dict, inputs: Path) -> int:
    """Compare both inferred formulas to the same object's compiled outputs."""
    buf = inputs.read_bytes()
    if not buf or len(buf) % 11:
        raise ValueError("missing or truncated filter observations")
    for column, name in enumerate(("box", "tent"), 9):
        kernel = result["functions"][name]
        weights = sum(kernel["weights"], [])
        for i in range(0, len(buf), 11):
            value = sum(x * w for x, w in zip(buf[i:i+9], weights))
            if value // kernel["divisor"] != buf[i+column]:
                raise ValueError(f"{name} reconstruction differs at sample {i // 11}")
    return len(buf) // 11
