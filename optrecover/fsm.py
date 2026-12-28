"""Read a byte-indexed DFA from the controlled GCC x86-64 table kernel."""
from collections import deque
from itertools import combinations
from pathlib import Path
import re
import subprocess

from .binary import functions, section


def _branches(code):
    jumps = [x for x in code if x.startswith("j")]
    return {
        "conditional": sum(not x.startswith("jmp ") for x in jumps),
        "unconditional": sum(x.startswith("jmp ") for x in jumps),
        "evidence": jumps,
    }


def _decode(obj, code):
    """Resolve the three RIP-relative bases by relocation, not section size."""
    relocs = subprocess.check_output(
        ["objdump", "-r", "-j", ".text.decimal_table", obj], text=True
    )
    refs = sorted((int(offset, 16), name) for offset, name in re.findall(
        r"^([0-9a-f]+)\s+R_X86_64_PC32\s+(\.rodata\.[\w.]+)-0x0*4\s*$",
        relocs, re.M
    ))
    bases = [m[1] for x in code if (m := re.fullmatch(r"lea (\w+),\[rip\+0x0\]", x))]
    if len(refs) != 3 or set(bases) != {"r8", "rcx", "rdx"} or len(bases) != 3:
        raise ValueError("unrecognized DFA table references")
    names = dict(zip(bases, [name for _, name in refs]))
    # Model only the register assignment and loop shape of this GCC build.
    pattern = (
        r"movzx edx,BYTE PTR \[rdi\];lea rax,\[rax\+rax\*([1248])\];"
        r"add rdi,0x1;add rax,r8;movzx edx,BYTE PTR \[rcx\+rdx\*1\];"
        r"movzx eax,BYTE PTR \[rax\+rdx\*1\];cmp rsi,rdi;jne "
    )
    loop = re.search(pattern, ";".join(code))
    if not loop or "xor eax,eax" not in code or "movzx eax,BYTE PTR [rdx+rax*1]" not in code:
        raise ValueError("unsupported DFA indexing code")
    width = 1 + int(loop[1])
    tokens = section(obj, names["rcx"])
    edges = section(obj, names["r8"])
    accept = section(obj, names["rdx"])
    if (len(tokens) != 256 or set(tokens) != set(range(width))
            or not accept or not set(accept) <= {0, 1}
            or len(edges) != width * len(accept) or max(edges) >= len(accept)):
        raise ValueError("invalid DFA section dimensions or byte values")
    rows = [list(edges[i:i+width]) for i in range(0, len(edges), width)]
    return names, tokens, rows, accept


def _prefixes(rows):
    """Shortest access word for every reachable state, in token numbers."""
    prefix = {0: ()}
    queue = deque([0])
    while queue:
        s = queue.popleft()
        for token, dest in enumerate(rows[s]):
            if dest not in prefix:
                prefix[dest] = prefix[s] + (token,)
                queue.append(dest)
    return prefix


def _suffix(rows, accept, a, b):
    """BFS on state pairs. None means no word can distinguish the two states."""
    queue = deque([(a, b, ())])
    seen = {(a, b)}
    while queue:
        left, right, word = queue.popleft()
        if accept[left] != accept[right]:
            return word
        for token, pair in enumerate(zip(rows[left], rows[right])):
            if pair not in seen:
                seen.add(pair)
                queue.append((*pair, word + (token,)))
    return None


def analyze(obj: Path) -> dict:
    code = functions(obj)
    table = code["decimal_table"]
    names, tokens, rows, accept = _decode(obj, table)
    reps = [tokens.index(i) for i in range(len(rows[0]))]

    def spell(word):
        return bytes(reps[t] for t in word)

    def trace(s, data):
        path = [s]
        for byte in data:
            s = rows[s][tokens[byte]]
            path.append(s)
        return path

    prefix = _prefixes(rows)
    suffixes = {b""}
    witnesses = []
    for a, b in combinations(sorted(prefix), 2):
        word = _suffix(rows, accept, a, b)
        suffix = None if word is None else spell(word)
        if suffix is not None:
            suffixes.add(suffix)
        witnesses.append({"a": a, "b": b, "suffix": None if suffix is None else suffix.decode("latin1")})
    # The union of the witnesses separates every inequivalent reachable pair.
    signatures = {tuple(accept[trace(s, w)[-1]] for w in sorted(suffixes)) for s in prefix}

    # External grammar is a check, never an input to the table reconstruction.
    grammar = re.compile(rb"[+-]?[0-9]+(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?")
    probes = 0
    for word in prefix.values():
        head = spell(word)
        for c in range(256):
            for suffix in sorted(suffixes):
                data = head + bytes([c]) + suffix
                if bool(accept[trace(0, data)[-1]]) != bool(grammar.fullmatch(data)):
                    raise ValueError(f"DFA disagrees with independent grammar on {data!r}")
                probes += 1
    if accept[0] != bool(grammar.fullmatch(b"")):
        raise ValueError("DFA empty input mismatch")
    return {
        "branches": {name: _branches(code[name]) for name in ("decimal_table", "decimal_switch")},
        "sections_by_register": names,
        "index_evidence": [x for x in table if x.startswith(("movzx ", "lea ", "xor "))],
        "states": len(rows), "classes": len(reps), "transitions": rows,
        "byte_classes": list(tokens),
        "accepting": [i for i, val in enumerate(accept) if val],
        "rejecting_sinks": [i for i, row in enumerate(rows) if not accept[i] and set(row) == {i}],
        "prefixes": {str(s): spell(word).decode("latin1") for s, word in prefix.items()},
        "minimal_states": len(signatures), "pair_witnesses": witnesses,
        "grammar_probes": probes + 1,
        "traces": {s: trace(0, s.encode()) for s in ("-3.5e+2", "1e+", "1.", "1.0E0")},
    }
