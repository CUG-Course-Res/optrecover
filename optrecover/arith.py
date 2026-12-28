"""Recover arithmetic in the short GCC 13.3 x86-64 examples, without using names as classification features."""
from collections import Counter
from pathlib import Path
import re

from .binary import functions


# Match the entire return-value computation, not just the presence of an imul.
# M and K are operands to recover; neither comes from the function's name.
_UNSIGNED = "mov eax,edi;mov edx,M;imul rax,rdx;shr rax,K"
_CORRECTED = (
    "mov eax,edi;imul rax,rax,M;shr rax,0x20;"
    "sub edi,eax;shr edi,1;add eax,edi;shr eax,K"
)
_CORRECTED_KEEP_X = (
    "mov edx,edi;mov eax,edi;imul rdx,rdx,M;shr rdx,0x20;"
    "sub eax,edx;shr eax,1;add eax,edx;shr eax,K"
)
_SIGNED = "movsxd rax,edi;sar edi,0x1f;imul rax,rax,M;sar rax,K;sub eax,edi"

# The last two forms return x - 10*q and x - 7*q respectively.
_FORMS = (
    ("unsigned", 0, _UNSIGNED),
    ("corrected", 0, _CORRECTED),
    ("signed", 0, _SIGNED),
    ("unsigned", 10, _UNSIGNED + ";lea edx,[rax+rax*4];mov eax,edi;add edx,edx;sub eax,edx"),
    ("corrected", 7, _CORRECTED_KEEP_X + ";lea edx,[rax*8+0x0];sub edx,eax;mov eax,edi;sub eax,edx"),
)


def recover(instructions: list[str]) -> dict:
    """Prove a quotient/remainder identity, exhibit a counterexample, or abstain."""
    result = {"kind": "unknown", "evidence": instructions}
    body = instructions[1:] if instructions[:1] == ["endbr64"] else instructions
    for method, factor, form in _FORMS:
        pattern = re.escape(form + ";ret").replace("M", r"(0x[\da-f]+)").replace("K", r"(0x[\da-f]+|1)")
        match = re.fullmatch(pattern, ";".join(body))
        if match:
            break
    else:
        return result

    m, k = (int(value, 0) for value in match.groups())
    # imul r64,r64,imm32 sign-extends its immediate. Stick to positive values.
    bits = 32 if method == "unsigned" else 31
    if not 0 < m < (1 << bits):
        return result
    result.update(method=method, multiplier=hex(m), shift=k)
    if method == "corrected":
        if not 0 < k < 32:
            return result
        # h=floor(m*x/2^32); (h + ((x-h)>>1))>>k = floor((x+h)/2^(k+1)).
        m += 1 << 32
        k += 33
    elif not 32 <= k < 64:
        return result

    scale = 1 << k
    d = (scale + m // 2) // m
    if not 2 <= d < (1 << 32) or (factor and factor != d):
        return result
    error = d * m - scale
    result.update(divisor=d, effective_multiplier=m, effective_shift=k, error=error)
    signed = method == "signed"
    limit = (1 << 31) if signed else (1 << 32) - 1
    # For negative x the sign correction needs a *strictly* positive error.
    if 0 <= error and error * limit < scale and (not signed or error > 0):
        result["kind"] = "remainder" if factor else "quotient"
    elif not signed and not factor:
        # A failed sufficient condition is NOT a disproof. Check a concrete
        # candidate with the largest possible remainder near the u32 limit.
        x = (1 << 32) // d * d - 1
        actual = m * x // scale
        if actual != x // d:
            result.update(kind="counterexample", x=x, actual=actual, expected=x // d)
    return result


def analyze(obj: Path) -> dict:
    cases = {name: recover(code) for name, code in functions(obj).items()}
    counts = Counter(row["kind"] for row in cases.values())
    kinds = ("quotient", "remainder", "counterexample", "unknown")
    return {"functions": cases, "counts": {kind: counts[kind] for kind in kinds}}
