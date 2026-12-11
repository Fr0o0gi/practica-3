"""Integration tests for the virtual machine."""

import tempfile
import unittest
from pathlib import Path

from src.assembler import assemble
from src.interpreter import execute


class InterpreterTests(unittest.TestCase):
    """Verify memory operations and vector inversion."""

    def run_program(self, text):
        """Assemble and execute a temporary assembly program."""
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        root = Path(directory.name)
        source = root / "program.csv"
        binary = root / "program.bin"
        dump = root / "dump.csv"
        source.write_text(text, encoding="utf-8")
        assemble(source, binary)
        return execute(binary, dump, 100, 300)

    def test_load_read_write(self):
        """Verify constant loading, memory writing, and memory reading."""
        program = """LOAD_CONST,1,77
LOAD_CONST,2,100
WRITE,0,2,1
READ,3,0,2
"""
        memory = self.run_program(program)
        self.assertEqual(memory[100], 77)

    def test_copy_array(self):
        """Verify that three adjacent values are copied to a new range."""
        program = """LOAD_CONST,1,200
LOAD_CONST,2,210
LOAD_CONST,3,111
WRITE,0,1,3
LOAD_CONST,3,222
WRITE,1,1,3
LOAD_CONST,3,333
WRITE,2,1,3
READ,4,0,1
WRITE,0,2,4
READ,4,1,1
WRITE,1,2,4
READ,4,2,1
WRITE,2,2,4
"""
        memory = self.run_program(program)
        self.assertEqual(memory[210:213], [111, 222, 333])

    def test_nine_element_vector(self):
        """Verify the required nine-element vector transformation."""
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        root = Path(directory.name)
        binary = root / "vector.bin"
        dump = root / "vector.csv"
        source = Path(__file__).parent.parent / "examples"
        assemble(source / "not_vector9.csv", binary)
        memory = execute(binary, dump, 420, 428)
        expected = [-1, -2, -3, -8, -16, -43, -128, -256, -1025]
        self.assertEqual(memory[420:429], expected)

    def test_bitwise_not(self):
        """Verify that the NOT result is stored in memory."""
        program = """LOAD_CONST,1,300
LOAD_CONST,2,15
NOT,3,2
WRITE,0,1,3
"""
        memory = self.run_program(program)
        self.assertEqual(memory[300], -16)


if __name__ == "__main__":
    unittest.main()
