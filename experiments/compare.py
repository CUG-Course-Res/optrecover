"""Build, test and compare six functions on x86-64 Linux."""
import csv
import hashlib
import os
import platform
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FUNCTIONS = ("constants", "times10", "unused", "maximum", "plus1", "sum100")
FLAGS = ["-std=c11", "-march=x86-64", "-mtune=generic", "-ffunction-sections"]


def run(*args):
    return subprocess.check_output(args, text=True, env=dict(os.environ, LC_ALL="C"))


def inspect(obj, name):
    # Each function occupies its own ELF section, without inter-function padding.
    dump = run("objdump", "-drw", "-Mintel", "-j", ".text." + name, obj)
    rows = re.findall(r"^\s*[0-9a-f]+:\s*((?:[0-9a-f]{2}[ \t]+)+)(\S.*)$", dump, re.M)
    size = sum(len(raw.split()) for raw, _ in rows)
    symbols = run("nm", "-S", obj)
    expected = re.search(r"^\w+ (\w+) T " + name + "$", symbols, re.M)
    if not rows or not expected or size != int(expected[1], 16):
        raise ValueError(f"disassembly size mismatch: {obj} {name}")
    return dump, len(rows), size


def main():
    os.chdir(ROOT)
    target = run("gcc", "-dumpmachine").strip()
    if platform.system() != "Linux" or not target.startswith("x86_64") or "linux" not in target:
        raise SystemExit("Use Linux with x86-64 GCC.")
    Path("build").mkdir(exist_ok=True)
    log = [target, run("gcc", "--version").splitlines()[0],
           run("objdump", "--version").splitlines()[0], " ".join(FLAGS)]
    for file in ("src/examples.c", "src/check.c", "experiments/compare.py"):
        log.append(file + " " + hashlib.sha256(Path(file).read_bytes()).hexdigest())
    table = []
    for level in ("O0", "O1", "O2"):
        obj, exe = f"build/{level}.o", f"build/{level}"
        run("gcc", *FLAGS, "-" + level, "-c", "src/examples.c", "-o", obj)
        run("gcc", "-std=c11", "src/check.c", obj, "-o", exe)
        log.append(level + ": " + run(exe).strip())
        for name in FUNCTIONS:
            dump, count, size = inspect(obj, name)
            log.append(dump)
            table.append((name, level, count, size))
            print(f"{name:10} {level}: {count:2} instructions, {size:2} bytes")
    with open("experiments/results.csv", "w", newline="") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(("function", "level", "instructions", "bytes"))
        writer.writerows(table)
    Path("experiments/disassembly.txt").write_text("\n".join(log))


if __name__ == "__main__":
    main()
