"""GNU binutils adapter for the course's single-function ELF sections."""
from pathlib import Path
import re
import subprocess
import tempfile


def dump(obj: Path) -> str:
    return subprocess.check_output(
        ["objdump", "-drw", "-Mintel", "--no-show-raw-insn", obj], text=True
    )


def addressed(obj: Path) -> dict[str, list[tuple[int, str]]]:
    groups = {}
    rows = None
    for line in dump(obj).splitlines():
        if line.startswith("Disassembly of section "):
            rows = None
        header = re.fullmatch(r"[0-9a-f]+ <([^>]+)>:", line)
        if header:
            name = header[1]
            if name in groups:
                raise ValueError(f"duplicate symbol: {name}")
            rows = groups[name] = []
        match = re.match(r"^\s*([0-9a-f]+):\s+(.+)", line)
        if match and rows is not None:
            # With -w a relocation can share a line with the instruction.
            op = re.split(r"#|\s+[0-9a-f]+:\s+R_X86_64_", match[2])[0]
            rows.append((int(match[1], 16), " ".join(op.split())))
    if not groups or not all(groups.values()):
        raise ValueError(f"expected named functions in {obj}")
    return groups


def functions(obj: Path) -> dict[str, list[str]]:
    return {name: [op for _, op in body] for name, body in addressed(obj).items()}


def section(obj: Path, name: str) -> bytes:
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / "section"
        # Supplying a separate destination prevents objcopy rewriting the input.
        subprocess.run(["objcopy", f"--dump-section={name}={path}", obj,
                        Path(directory) / "copy.o"], check=True)
        return path.read_bytes()
