"""Instruction definitions and binary encoding for variant 23."""

from dataclasses import dataclass

INSTRUCTION_SIZE = 5
MEMORY_SIZE = 4096
REGISTER_COUNT = 32

@dataclass(frozen=True)
class Instruction:
    """Decoded instruction fields."""

    opcode: int
    b: int = 0
    c: int = 0
    d: int = 0


SPECS = {
    "LOAD_CONST": (57, (8, 5, 19)),
    "READ": (49, (8, 5, 10, 5)),
    "WRITE": (22, (8, 10, 5, 5)),
    "NOT": (133, (8, 5, 5)),
}


def _check_field(value: int, width: int, name: str) -> None:
    """Validate that a non-negative value fits its bit field."""
    if not isinstance(value, int) or value < 0:
        raise ValueError(f"{name} must be a non-negative integer")
    if value >= 1 << width:
        raise ValueError(f"{name} does not fit in {width} bits")


def encode_fields(fields: tuple[int, ...], widths: tuple[int, ...]) -> bytes:
    """Pack fields in the specification's least-significant-bit order."""
    if len(fields) != len(widths):
        raise ValueError("Field count does not match the instruction format")
    packed = 0
    shift = 0
    for value, width in zip(fields, widths):
        _check_field(value, width, "Field")
        packed |= value << shift
        shift += width
    return packed.to_bytes(INSTRUCTION_SIZE, "little")


def decode_fields(data: bytes, widths: tuple[int, ...]) -> tuple[int, ...]:
    """Unpack fields from one five-byte instruction."""
    if len(data) != INSTRUCTION_SIZE:
        raise ValueError("An instruction must contain exactly five bytes")
    packed = int.from_bytes(data, "little")
    fields = []
    shift = 0
    for width in widths:
        fields.append((packed >> shift) & ((1 << width) - 1))
        shift += width
    return tuple(fields)


def encode_instruction(name: str, values: tuple[int, ...]) -> bytes:
    """Encode a named instruction after validating its operands."""
    if name not in SPECS:
        raise ValueError(f"Unknown instruction: {name}")
    opcode, widths = SPECS[name]
    return encode_fields((opcode, *values), widths)


def decode_instruction(data: bytes) -> Instruction:
    """Decode an instruction and reject unsupported opcodes."""
    opcode = data[0]
    for name, (candidate, widths) in SPECS.items():
        if opcode == candidate:
            values = decode_fields(data, widths)[1:]
            padded = (*values, 0, 0)
            return Instruction(opcode, *padded[:3])
    raise ValueError(f"Unsupported opcode: {opcode}")
