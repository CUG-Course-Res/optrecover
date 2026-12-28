"""Probe coverage beyond the six hand-designed examples; no fitting in this run."""
from collections import Counter
from pathlib import Path
import json
import os
import subprocess

from . import arith, binary
from .__main__ import FLAGS, ROOT, run


def survey():
    # The recovery API sees one list of instructions, never the symbol or d.
    functions = {f"probe{i:03}": d for i, d in enumerate(range(2, 256))}
    source = "#include <stdint.h>\n" + "".join(
        f"uint32_t {name}(uint32_t x) {{ return x / {d}u; }}\n"
        for name, d in functions.items()
    )
    rows = {}
    for level in ("-O0", "-O1", "-O2", "-O3", "-Os"):
        obj = Path("build") / f"survey{level}.o"
        subprocess.run(["gcc", *FLAGS, level, "-x", "c", "-c", "-", "-o", obj],
                       input=source, text=True, check=True)
        decoded = binary.functions(obj)
        if decoded.keys() != functions.keys():
            raise ValueError(f"missing or merged symbol in {obj}")
        unknown, wrong = [], []
        methods = Counter()
        for name, instructions in decoded.items():
            result = arith.recover(instructions)
            expected = functions[name]
            if result["kind"] == "unknown":
                unknown.append(expected)
            elif result["kind"] == "quotient" and result["divisor"] == expected:
                methods[result["method"]] += 1
            else:
                wrong.append({"expected": expected, "result": result})
        rows[level] = {"correct": sum(methods.values()), "methods": dict(methods),
                       "unknown": unknown, "wrong": wrong}
        print(f"{level}: {sum(methods.values())} recovered, "
              f"{len(unknown)} unknown, {len(wrong)} wrong")
    return {"toolchain": run("gcc", "--version").splitlines()[0],
            "flags": FLAGS, "denominators": [2, 255], "levels": rows}


def main():
    os.chdir(ROOT)
    os.environ["LC_ALL"] = "C"
    Path("build").mkdir(exist_ok=True)
    results = survey()
    Path("build/survey.json").write_text(json.dumps(results, indent=2) + "\n")
    if any(row["wrong"] for row in results["levels"].values()):
        raise SystemExit("a recognized divisor was wrong; inspect build/survey.json")


if __name__ == "__main__":
    main()
