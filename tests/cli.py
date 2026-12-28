"""Exercise the installed interface through byte pipes, including failure paths."""
import os
from pathlib import Path
import re
import subprocess as sp
import tempfile
import unittest

EXE = Path(os.getenv("BEHOLD", "target/behold")).resolve()
CORPUS = Path("target/corpus").resolve()
ANSI = re.compile(rb"\x1b\[[0-9;]*m")
COLOR = "--color=always"
SOURCE = b"def hello():\n    return 42\n# tail"


def invoke(*args, data=b"", ok=True, **kwargs):
    run = sp.run([EXE, *args], input=data, capture_output=True, timeout=10, **kwargs)
    if (run.returncode == 0) != ok or run.returncode == 101:
        raise AssertionError((args, run.returncode, run.stderr[:250]))
    return run.stdout


class Stream(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.root = Path(cls.tmp.name)
        cls.path = cls.root / "-file.py"
        cls.path.write_bytes(SOURCE)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_help(self):
        self.assertIn("📖".encode(), invoke("--help", env=dict(os.environ, CLI_PLAIN="0")))
        self.assertTrue(invoke("--plain", "--help").isascii())

    def test_raw(self):
        self.assertEqual(invoke(CORPUS / "binary"), bytes(range(256)) * 32)

    def test_stdin(self):
        data = bytes(range(256)) * 1024
        self.assertEqual(invoke(data=data), data)

    def test_many(self):
        self.assertEqual(invoke(self.path, "-", self.path, data=b"input"), SOURCE + b"input" + SOURCE)

    def test_double_dash(self):
        self.assertEqual(invoke("--", self.path.name, cwd=self.root), SOURCE)

    def test_bbat(self):
        out = invoke("-pp", COLOR, "-r", "1:2", "--", self.path)
        self.assertRegex(out, ANSI)
        self.assertEqual(ANSI.sub(b"", out), SOURCE[:-6])

    def test_bat(self):
        out = invoke(COLOR, "--style=plain", "--paging=never", "--line-range", "2:3", "--", self.path)
        self.assertRegex(out, ANSI)
        self.assertEqual(ANSI.sub(b"", out), SOURCE[13:])

    def test_negative(self):
        self.assertEqual(invoke("-r", "-2:", self.path), SOURCE[13:])

    def test_relative_end(self):
        self.assertEqual(invoke("-r", "2:-1", self.path), SOURCE[13:])

    def test_centered_context(self):
        self.assertEqual(invoke("-r", "2::1", self.path), SOURCE)
        self.assertEqual(invoke("-r", "1::1", self.path), SOURCE[:-6])

    def test_long_numbered(self):
        data = b"x" * 131072 + b"\ny"
        self.assertEqual(invoke("-n", data=data), b"1\t" + data[:-1] + b"2\ty")

    def test_context(self):
        self.assertEqual(invoke("-r", "2:+0", self.path), SOURCE[13:-6])

    def test_source_budget(self):
        out = invoke(COLOR, "--max-bytes", "3", self.path)
        self.assertGreater(len(out), 3)
        self.assertEqual(ANSI.sub(b"", out), b"def")

    def test_zero(self):
        self.assertEqual(invoke("--max-bytes", "0", self.path), b"")

    def test_row_limit(self):
        self.assertEqual(invoke("--max-lines", "1", self.path), SOURCE[:13])

    def test_bound_stdin(self):
        with sp.Popen([EXE, "--max-bytes", "3", "-"], stdin=sp.PIPE, stdout=sp.PIPE) as p:
            p.stdin.write(b"abc")
            p.stdin.flush()
            try:
                self.assertEqual(p.wait(timeout=2), 0)
                self.assertEqual(p.stdout.read(), b"abc")
            finally:
                if p.poll() is None:
                    p.kill()

    def test_bad_args(self):
        for args in (("--missing",), ("-r", "bogus"), ("--max-bytes", "18446744073709551616")):
            invoke(*args, self.path, ok=False)

    def test_missing(self):
        invoke(self.root / "absent", ok=False)

    def test_pipe(self):
        for args in ([], [COLOR]):
            with sp.Popen([EXE, *args, CORPUS / "huge.py"], stdout=sp.PIPE) as p:
                p.stdout.read(8)
                p.stdout.close()
                self.assertEqual(p.wait(timeout=5), 0)

    def test_io_error(self):
        with open("/dev/full", "wb") as full:
            p = sp.run([EXE, self.path], stdout=full, stderr=sp.PIPE, timeout=5)
            self.assertNotIn(p.returncode, (0, 101))

    def test_unsafe(self):
        for name in ("controls", "binary", "invalid", "spoof", "noise"):
            text = ANSI.sub(b"", invoke(COLOR, CORPUS / name)).decode()
            self.assertNotRegex(text, r"[\x00-\x08\x0b-\x1f\x7f-\x9f\u202a-\u202e\u2066-\u2069]")

    def test_bidi_mark(self):
        self.assertNotIn("\u061c".encode(), invoke(COLOR, data="a\u061cb".encode()))

    def test_colored_crlf(self):
        data = b"# comment\r\ndef x(): return 42\r\n"
        self.assertEqual(ANSI.sub(b"", invoke(COLOR, "-l", "py", data=data)), data.replace(b"\r", b""))

    def test_chunk_delimiter(self):
        path = self.root / "split.c"
        path.write_bytes(b" " * 65535 + b"/* comment */ int x;")
        self.assertIn(b"\x1b[3;90m/* comment */", invoke(COLOR, path))

    def test_unicode_boundary(self):
        for name in ("split.txt", "windows"):
            src = CORPUS / name
            self.assertEqual(ANSI.sub(b"", invoke(COLOR, src)), src.read_bytes().replace(b"\r\n", b"\n"))

    def test_themes(self):
        for theme in ("dark", "light"):
            self.assertIn(b"38;2;", invoke(COLOR, "--theme", theme, self.path))

    def test_full_corpus(self):
        for name in CORPUS.iterdir():
            with self.subTest(file=name.name):
                run = sp.run([EXE, COLOR, "--", name], stdout=sp.DEVNULL, stderr=sp.PIPE, timeout=45)
                self.assertEqual(run.returncode, 0, run.stderr[:200])

    def test_corpus(self):
        for f in CORPUS.iterdir():
            with self.subTest(file=f.name):
                invoke(COLOR, "--max-bytes", "524288", "--max-lines", "80", f)


if __name__ == "__main__":
    unittest.main()
