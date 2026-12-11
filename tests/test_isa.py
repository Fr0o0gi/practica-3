""""Tests for instruction encoding and decoding."""

import unittest

from src.isa import decode_fields, encode_fields, encode_instruction


class EncodingTests(unittest.TestCase):
    """Check specification examples and field validation."""

    def test_load_constant_example(self):
        """Check the LOAD_CONST specification bytes."""
        self.assertEqual(
            encode_instruction("LOAD_CONST", (13, 676)),
            bytes.fromhex("39 8D 54 00 00"),
        )

    def test_read_example(self):
        """Check the READ specification bytes."""
        self.assertEqual(
            encode_instruction("READ", (28, 807, 16)),
            bytes.fromhex("31 FC 64 08 00"),
        )

    def test_write_example(self):
        """Check the WRITE specification bytes."""
        self.assertEqual(
            encode_instruction("WRITE", (468, 18, 3)),
            bytes.fromhex("16 D4 C9 01 00"),
        )

    def test_not_example(self):
        """Check the NOT specification bytes."""
        self.assertEqual(
            encode_instruction("NOT", (0, 26)),
            bytes.fromhex("85 40 03 00 00"),
        )

    def test_decode_fields(self):
        """Check decoding of the constant-load example."""
        self.assertEqual(
            decode_fields(bytes.fromhex("39 8D 54 00 00"), (8, 5, 19)),
            (57, 13, 676),
        )

    def test_overflow_is_rejected(self):
        """Reject values that exceed their field width."""
        with self.assertRaises(ValueError):
            encode_fields((256,), (8,))


if __name__ == "__main__":
    unittest.main()
