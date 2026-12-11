"""CSV assembler for the educational virtual machine."""

import argparse
import csv
from pathlib import Path

try:
    from .isa import SPECS, encode_instruction
except ImportError:
    from isa import SPECS, encode_instruction


def parse_source(path: Path) -> list[tuple[str, tuple[int, ...]]]:
    """Parse CSV rows into mnemonic and integer operands."""
    program = []
    with path.open(encoding="utf-8", newline="") as source:
        for line_number, row in enumerate(csv.reader(source), 1):
            if not row or row[0].strip().startswith("#"):
                continue
            name = row[0].strip().upper()
            if name not in SPECS:
                raise ValueError(
                    f"Line {line_number}: unknown command {name}"
                )
            widths = SPECS[name][1][1:]
            if len(row) != len(widths) + 1:
                raise ValueError(f"Line {line_number}: wrong operand count")
            try:
                operands = tuple(int(item.strip(), 0) for item in row[1:])
            except ValueError as error:
                raise ValueError(
                    f"Line {line_number}: invalid integer"
                ) from error
            program.append((name, operands))
    return program


def assemble(source: Path, output: Path, testing: bool = False) -> int:
    """Translate CSV source to a binary file and return instruction count."""
    program = parse_source(source)
    encoded = [encode_instruction(name, args) for name, args in program]
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(b"".join(encoded))
    if testing:
        for name, args in program:
            print({"command": name, "fields": args})
        byte_rows = [
            [f"0x{byte:02X}" for byte in item] for item in encoded
        ]
        print(byte_rows)
    print(f"Assembled instructions: {len(encoded)}")
    return len(encoded)


def main() -> None:
    """Run the assembler command-line interface."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="CSV source program")
    parser.add_argument("output", type=Path, help="Binary output file")
    parser.add_argument(
        "--test", action="store_true", help="Show fields and bytes"
    )
    args = parser.parse_args()
    assemble(args.source, args.output, args.test)


if __name__ == "__main__":
    main()
