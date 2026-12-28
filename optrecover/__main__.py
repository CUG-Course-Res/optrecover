"""Build and check only this repository's C kernels on Linux x86-64."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import subprocess

from . import arith, binary, dot, filter, fsm

ROOT = Path(__file__).resolve().parents[1]
CASES = {"arith": (arith, "-O2"), "fsm": (fsm, "-O2"),
         "dot": (dot, "-O3"), "filter": (filter, "-O2")}
FLAGS = ["-std=c11", "-march=x86-64", "-mtune=generic", "-ffunction-sections",
         "-Wall", "-Wextra", "-Werror"]


def run(*args):
    return subprocess.check_output(args, text=True).strip()


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def experiment(name):
    module, level = CASES[name]
    obj = Path(f"build/{name}.o")
    exe = Path(f"build/check-{name}")
    src = Path(f"kernels/{name}.c")
    cmd = ["gcc", *FLAGS, level, "-c", str(src), "-o", str(obj)]
    run(*cmd)
    run("gcc", *FLAGS, "-O0", f"checks/{name}.c", obj, "-o", exe)
    samples = Path("build/pixels.bin")
    checks = run(exe, samples) if name == "filter" else run(exe)
    obj.with_suffix(".asm").write_text(binary.dump(obj))
    result = module.analyze(obj)
    if name == "filter":
        result["replayed_pixels"] = filter.replay(result, samples)
    result.update(command=" ".join(cmd), source_sha256=digest(src),
                  object_sha256=digest(obj), checks=checks)
    return result


def summarize(name, data):
    print(f"\n[{name}] {data['checks']}")
    if name == "fsm":
        print(f"  {data['states']} states, {data['classes']} byte classes, "
              f"accepting={data['accepting']}, {data['grammar_probes']} grammar probes")
        for word, trace in data["traces"].items():
            print(f"  {word:10} {trace}  {'accept' if trace[-1] in data['accepting'] else 'reject'}")
        return
    for symbol, row in data["functions"].items():
        if name == "arith":
            kind = row["kind"]
            label = f"{row.get('method', '')} {kind}"
            if kind in ("quotient", "remainder"):
                op = "/" if kind == "quotient" else "%"
                label += f": x {op} {row['divisor']}"
            if kind == "counterexample":
                label += f": x={row['x']}, got {row['actual']} instead of {row['expected']}"
        elif name == "dot":
            label = row.get("reason") or (
                f"{row['kind']}, {row['stride_bytes']} B, "
                f"{row['elements_per_iteration']} pairs/iteration, tail={row['tail']}")
        else:
            label = f"{row['weights']} / {row['divisor']}, {data['replayed_pixels']} pixels replayed"
        print(f"  {symbol:20} {label}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", nargs="?", choices=["all", *CASES], default="all")
    parser.add_argument("--evidence", action="store_true", help="also print JSON evidence")
    args = parser.parse_args()
    os.chdir(ROOT)
    os.environ["LC_ALL"] = "C"
    if platform.system() != "Linux" or platform.machine() != "x86_64" or not run(
            "gcc", "-dumpmachine").startswith("x86_64-linux"):
        parser.error("use Linux x86-64 and native GCC (reference: Ubuntu GCC 13.3.0)")
    Path("build").mkdir(exist_ok=True)
    env = [run(tool, "--version").splitlines()[0] for tool in ("gcc", "objdump")]
    print(" | ".join(env))
    for name in CASES if args.case == "all" else (args.case,):
        out = Path(f"build/{name}.json")
        out.unlink(missing_ok=True)
        result = experiment(name)
        result["toolchain"] = env
        summarize(name, result)
        evidence = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
        out.write_text(evidence)
        if args.evidence:
            print(evidence)


if __name__ == "__main__":
    main()
