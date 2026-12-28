"""Compare fixed templates and data-flow recovery on machine code alone."""
from collections import Counter
from pathlib import Path
import json
import os
import subprocess

from . import arith, binary, flow
from .__main__ import FLAGS, ROOT, run


def evaluate(decoded, expected):
    results = {}
    for name, match in (("template", arith.recover), ("flow", flow.recover)):
        wrong, unknown, methods = [], [], Counter()
        for symbol, d in expected.items():
            answer = match(decoded[symbol])
            if name == "template":
                answer = ((answer["method"], answer["divisor"])
                          if answer["kind"] == "quotient" else None)
            if answer is None:
                unknown.append(d)
            elif answer[1] == d:
                methods[answer[0]] += 1
            else:
                wrong.append({"expected": d, "result": answer})
        results[name] = {"correct": sum(methods.values()), "methods": dict(methods),
                         "unknown": unknown, "wrong": wrong}
        print(f"  {name:8} {sum(methods.values())} recovered, "
              f"{len(unknown)} unknown, {len(wrong)} wrong")
    return results


def survey():
    # 2..255 was inspected during development; 256..511 is the holdout.
    expected = {f"probe{i:03}": d for i, d in enumerate(range(2, 512))}
    source = "#include <stdint.h>\n" + "".join(
        f"uint32_t {name}(uint32_t x) {{ return x / {d}u; }}\n"
        for name, d in expected.items()
    )
    rows = {}
    for level in ("-O0", "-O1", "-O2", "-O3", "-Os"):
        obj = Path("build") / f"survey{level}.o"
        subprocess.run(["gcc", *FLAGS, level, "-x", "c", "-c", "-", "-o", obj],
                       input=source, text=True, check=True)
        decoded = binary.functions(obj)
        if decoded.keys() != expected.keys():
            raise ValueError(f"missing or merged symbol in {obj}")
        rows[level] = {}
        for lo, hi in [(2, 255), (256, 511)]:
            print(f"{level} d={lo}..{hi}")
            group = {name: d for name, d in expected.items() if lo <= d <= hi}
            rows[level][f"{lo}..{hi}"] = evaluate(decoded, group)
    return {"toolchain": run("gcc", "--version").splitlines()[0],
            "flags": FLAGS, "levels": rows}


def main():
    os.chdir(ROOT)
    os.environ["LC_ALL"] = "C"
    Path("build").mkdir(exist_ok=True)
    results = survey()
    Path("build/survey.json").write_text(json.dumps(results, indent=2) + "\n")
    if any(r["wrong"] for row in results["levels"].values() for g in row.values() for r in g.values()):
        raise SystemExit("a recognized divisor was wrong; inspect build/survey.json")


if __name__ == "__main__":
    main()
