import pathlib
import subprocess
import sys
import tempfile
import unittest


SCRIPT = pathlib.Path(__file__).resolve().parents[3] / "scripts" / "s3g-decompiler.py"


class DecompilerTest(unittest.TestCase):
    def decompile(self, data, *args):
        with tempfile.TemporaryDirectory() as directory:
            path = pathlib.Path(directory) / "input.x3g"
            path.write_bytes(data)
            return subprocess.run(
                [sys.executable, str(SCRIPT), *args, str(path)],
                capture_output=True, text=True, timeout=5,
            )

    def test_string_commands_and_offsets(self):
        data = (b"\x95\x00\x01\x02\x03caf\xe9\x00"
                b"\x99\x01\x00\x00\x00build\x00")
        result = self.decompile(data, "-o")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('1 [0]: (149) Display message, options 0x00, position (1, 2), timeout 3 s, message "café"', result.stdout)
        self.assertIn('2 [10]: (153) Start build notification, steps 1, name "build"', result.stdout)
        self.assertTrue(result.stdout.endswith("EOF\n"))

    def test_tool_queries_with_and_without_payload(self):
        result = self.decompile(b"\x0a\x00\x19\x34\x12\x02\x0a\x01\x02")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("(10) Tool 0: (25) Read from EEPROM offset 4660, 2 bytes", result.stdout)
        self.assertIn("(10) Tool 1: (2) Get toolhead temperature", result.stdout)

    def test_framed_command_and_offsets(self):
        result = self.decompile(b"\xd5\x01\x03\xe2\x03", "-o")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("1 [0]: (3) Clear buffer", result.stdout)
        self.assertIn("2 [4]: (3) Clear buffer", result.stdout)
        self.assertNotIn("CRC fails", result.stdout)

    def test_truncated_commands_fail(self):
        for data in (b"\x95\x00\x00\x00\x00unterminated",
                     b"\x99\x00\x00\x00\x00unterminated",
                     b"\x0a\x00\x19\x01",
                     b"\xd5\x01\x03"):
            with self.subTest(data=data):
                result = self.decompile(data)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("file appears to be truncated", result.stderr)


if __name__ == "__main__":
    unittest.main()
