"""Small abstract interpreter for the unsigned quotient corpus.

Keep only proven shapes. Values are (tag, parameters...), independent of the
chosen physical register. Neither the symbol nor the reference d is an input.
"""
import re

X = ("input", 0)


def _shift(value, k):
    if not k:
        return value
    match value:
        case ("input", p) if p + k < 32:
            return ("input", p + k)
        case ("product", m, p) if k >= 32:
            return ("high", m, k, p)
        case ("high", m, bits, p):
            return ("high", m, bits + k, p)
        case ("difference", m) if k == 1:
            return ("half", m)
        case ("corrected", m):
            return ("high", m + 2**32, 33 + k, 0)
    raise ValueError("unhandled shift")


def _combine(op, a, b):
    # h=floor(mx/2^32) lies between 0 and x. Neither x-h nor
    # h+floor((x-h)/2) wraps. Check that both uses refer to the *same* h.
    if op == "sub" and a == X and b[0] == "high" and b[2:] == (32, 0) and b[1] < 2**32:
        return ("difference", b[1])
    for high, half in ((a, b), (b, a)):
        if op == "add" and half[0] == "half" and high == ("high", half[1], 32, 0):
            return ("corrected", half[1])
    raise ValueError("unknown correction")


def _execute(code):
    body = code[1:] if code[:1] == ["endbr64"] else code
    if body[-1:] != ["ret"]:
        raise ValueError("missing return")
    body = body[:-1]
    frame = body[:2] == ["push rbp", "mov rbp,rsp"] and body[-1:] == ["pop rbp"]
    if frame:
        body = body[2:-1]
    regs = {"edi": X}
    # The ABI only supplies the low 32 bits of edi. A write to edi clears
    # the high half and makes the full register available as zero-extended.
    written = set()

    def key(reg):
        if frame and reg == "DWORD PTR [rbp-0x4]":
            return "spill"
        if not re.fullmatch("[re](?:[abcd]x|di|si)", reg):
            raise ValueError("unexpected operand")
        return "e" + reg[1:]

    def get(reg):
        k = key(reg)
        if reg.startswith("r") and k not in written:
            raise ValueError("unknown high bits")
        value = regs[k]
        if value[0] == "product" and not reg.startswith("r"):
            raise ValueError("product truncated before shift")
        return value

    for ins in body:
        op, rest = ins.split(" ", 1)
        dst, *args = rest.split(",")
        wide = dst.startswith("r")
        src = args[0] if args else None
        if op == "mov" and len(args) == 1:
            if src.startswith("0x") and int(src, 0) < 2**32:
                value = ("imm", int(src, 0))
            else:
                value = get(src)
        elif op == "shr" and len(args) == 1:
            value = _shift(get(dst), int(src, 0) % (64 if wide else 32))
        elif op == "imul" and wide and len(args) in (1, 2):
            if len(args) == 2:
                # 3-operand imul sign-extends its immediate.
                m = int(args[1], 0)
                if not 0 < m < 2**31:
                    raise ValueError("nonpositive immediate")
                pair = [get(src), ("imm", m)]
            else:
                pair = [get(dst), get(src)]
            if pair[0][0] == "imm":
                pair.reverse()
            a, b = pair
            if a[0] != "input" or b[0] != "imm" or not b[1]:
                raise ValueError("not multiplication by a constant")
            value = ("product", b[1], a[1])
        elif op in ("add", "sub") and len(args) == 1 and not wide:
            value = _combine(op, get(dst), get(src))
        elif op == "xor" and args == [dst]:
            value = ("imm", 0)
        elif op == "div" and not wide and not args:
            if get("eax") != X or get("edx") != ("imm", 0) or get(dst)[0] != "imm":
                raise ValueError("unexpected dividend or divisor")
            value = ("direct", get(dst)[1])
            regs.pop("edx", None)
            dst = "eax"
        else:
            raise ValueError("unsupported instruction")
        regs[key(dst)] = value
        written.add(key(dst))
    return get("eax")


def recover(code):
    try:
        value = _execute(code)
    except (ValueError, KeyError, IndexError):
        return None
    match value:
        case ("input", p) if p > 0:
            return ("shift", 1 << p)
        case ("direct", d) if d >= 2:
            return ("div", d)
        case ("high", m, k, p):
            # y=x>>p; prove floor(my/2^k)=floor(y/d) on y's smaller domain.
            # Then floor(floor(x/2^p)/d)=floor(x/(2^p*d)).
            scale = 1 << k
            d = (scale + m // 2) // m
            error = d*m - scale
            if 2 <= d << p < 2**32 and 0 <= error * (2**(32-p)-1) < scale:
                method = "preshift" if p else "corrected" if m >= 2**32 else "multiply"
                return (method, d << p)
    return None
