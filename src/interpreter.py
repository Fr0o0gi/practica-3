"""Interpreter for the variant 23 educational virtual machine."""

import argparse
import csv
from pathlib import Path

try:
    from .isa import INSTRUCTION_SIZE, MEMORY_SIZE, REGISTER_COUNT, SPECS
except ImportError:
    from isa import INSTRUCTION_SIZE, MEMORY_SIZE, REGISTER_COUNT, SPECS


def _decode(raw: int) -> tuple[int, int, int, int]:
    """Extract opcode and operand fields from a packed instruction."""
    data = raw.to_bytes(INSTRUCTION_SIZE, "little")
    opcode = data[0]
    for name, (candidate, widths) in SPECS.items():
        if opcode == candidate:
            packed = int.from_bytes(data, "little")
            fields = []
            shift = 8
            for width in widths[1:]:
                fields.append((packed >> shift) & ((1 << width) - 1))
                shift += width
            return (opcode, *fields, 0, 0)[:4]
    raise ValueError(f"Unsupported opcode: {opcode}")


def _check_address(address: int, size: int) -> None:
    """Reject addresses outside the unified memory array."""
    if address < 0 or address >= size:
        raise ValueError(f"Memory address out of range: {address}")


def execute(binary: Path, dump: Path, start: int, end: int) -> list[int]:
    """Execute a binary program and write the requested memory range as CSV."""
    code = binary.read_bytes()
    if len(code) % INSTRUCTION_SIZE:
        raise ValueError("Binary size is not a multiple of five bytes")
    memory = [0] * MEMORY_SIZE
    count = len(code) // INSTRUCTION_SIZE
    for index in range(count):
        chunk = code[index * INSTRUCTION_SIZE:(index + 1) * INSTRUCTION_SIZE]
        memory[index] = int.from_bytes(chunk, "little")
    registers = [0] * REGISTER_COUNT
    pc = 0
    while pc < count:
        opcode, b, c, d = _decode(memory[pc])
        if opcode == 57:
            registers[b] = c
        elif opcode == 49:
            address = registers[d] + c
            _check_address(address, MEMORY_SIZE)
            registers[b] = memory[address]
        elif opcode == 22:
            address = registers[c] + b
            _check_address(address, MEMORY_SIZE)
            memory[address] = registers[d]
        elif opcode == 133:
            registers[b] = ~registers[c]
        pc += 1
    if start < 0 or end < start or end >= MEMORY_SIZE:
        raise ValueError("Invalid dump address range")
    dump.parent.mkdir(parents=True, exist_ok=True)
    with dump.open("w", encoding="utf-8", newline="") as target:
        writer = csv.writer(target)
        writer.writerow(("address", "value"))
        writer.writerows(
            (address, memory[address]) for address in range(start, end + 1)
        )
    return memory


def main() -> None:
    """Run the interpreter command-line interface."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binary", type=Path, help="Assembled binary program")
    parser.add_argument("dump", type=Path, help="CSV memory dump output")
    parser.add_argument("start", type=int, help="First memory address")
    parser.add_argument("end", type=int, help="Last memory address")
    args = parser.parse_args()
    execute(args.binary, args.dump, args.start, args.end)
    print(f"Memory dump written to {args.dump}")


if __name__ == "__main__":
    main()
