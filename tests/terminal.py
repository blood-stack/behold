"""Linux PTY checks. Keep the slave open to inspect termios after exit."""
import fcntl
import os
from pathlib import Path
import pty
import re
import select
import signal
import struct
import subprocess
import termios
import time
import unittest

EXE = Path(os.getenv("BEHOLD", "target/behold")).resolve()
CORPUS = Path("target/corpus").resolve()
CSI = re.compile(rb"\x1b\[[0-?]*[ -/]*[@-~]")


class Terminal(unittest.TestCase):
    def start(self, *args):
        self.master, self.slave = pty.openpty()
        self.addCleanup(os.close, self.master)
        self.addCleanup(os.close, self.slave)
        self.resize(80, 24)
        self.before = termios.tcgetattr(self.slave)
        self.proc = subprocess.Popen([EXE, *args], stdin=self.slave, stdout=self.slave,
                                     stderr=self.slave, start_new_session=True)
        self.addCleanup(self.stop)

    def stop(self):
        if self.proc.poll() is None:
            self.proc.kill()
        self.proc.wait(timeout=3)

    def resize(self, cols, rows):
        fcntl.ioctl(self.slave, termios.TIOCSWINSZ, struct.pack("HHHH", rows, cols, 0, 0))

    def expect(self, text, keys=b"", timeout=5):
        if keys:
            os.write(self.master, keys)
        data = bytearray()
        until = time.monotonic() + timeout
        while time.monotonic() < until:
            if select.select([self.master], [], [], 0.05)[0]:
                data.extend(os.read(self.master, 65536))
                if text in data or text in CSI.sub(b"", data):
                    return bytes(data)
                if len(data) > 262144:
                    del data[:-65536]
            elif self.proc.poll() is not None:
                break
        self.fail(f"expected {text!r}, exit {self.proc.poll()}, tail {data[-180:]!r}")

    def finish(self, sig=None):
        if sig:
            self.proc.send_signal(sig)
        else:
            os.write(self.master, b"q")
        status = self.proc.wait(timeout=3)
        self.assertIn(status, (0, -sig, 128 + sig) if sig else (0,))
        self.assertEqual(termios.tcgetattr(self.slave), self.before)

    def open(self):
        self.start(CORPUS / "medium.py")
        return self.expect(b"row_0000020")

    def test_alternate(self):
        data = self.open()
        self.assertIn(b"\x1b[?1049h", data)
        self.assertIn(b"\x1b[2J", data)
        self.finish()

    def test_keep_screen(self):
        self.start("-X", CORPUS / "medium.py")
        data = self.expect(b"row_0000000")
        self.assertNotIn(b"\x1b[?1049h", data)
        self.assertNotIn(b"\x1b[2J", data)
        self.finish()

    def test_interrupt(self):
        self.open()
        self.finish(signal.SIGINT)

    def test_termination(self):
        self.open()
        self.finish(signal.SIGTERM)

    def test_first_frame(self):
        self.start(CORPUS / "huge.py")
        self.expect(b"row_0000020")
        io = Path(f"/proc/{self.proc.pid}/io").read_text()
        self.assertLess(int(re.search(r"rchar: (\d+)", io)[1]), (CORPUS / "huge.py").stat().st_size)
        self.finish()

    def test_pages(self):
        self.open()
        self.expect(b"row_0000030", b" ")
        self.expect(b"row_0000000", b"b")
        self.expect(b"row_0016383", b"G")
        self.expect(b"row_0000000", b"g")
        self.finish()

    def test_help(self):
        self.open()
        self.expect(b"Behold help", b"H")
        self.expect(b"row_0000000", b"q")
        self.expect(b"Behold help", b"\x1bOP")
        self.expect(b"row_0000000", b"q")
        self.finish()

    def test_repeat_search(self):
        self.open()
        self.expect(b"row_0001000", b"/row_0001000\r")
        self.expect(b"row_0002000", b"/2000\r")
        self.expect(b"row_0012000", b"n")
        self.expect(b"row_0002000", b"N")
        self.finish()

    def test_horizontal(self):
        self.open()
        self.expect(b"0000000()", b"l")
        self.expect(b"def row_0000000", b"h")
        self.finish()

    def test_row_budget(self):
        self.start("--max-lines", "10", CORPUS / "medium.py")
        data = self.expect(b"1/10")
        self.assertNotIn(b"row_0000010", data)
        self.finish()

    def test_search(self):
        self.open()
        data = self.expect(b"row_0001214", b"/row_0001214\r")
        self.assertIn(b"\x1b[7m", data)
        self.expect(b"row_0000100", b"?row_0000100\r")
        self.finish()

    def test_files(self):
        self.start(CORPUS / "medium.py", CORPUS / "sample.blood")
        self.expect(b"row_0000000")
        self.expect(b"answer", b"]")
        self.expect(b"row_0000000", b":p\r")
        self.finish()

    def test_jump(self):
        self.open()
        self.expect(b"row_0000999", b":1000\r")
        self.finish()

    def test_resize(self):
        self.open()
        self.resize(160, 45)
        self.proc.send_signal(signal.SIGWINCH)
        self.expect(b"row_0000040")
        self.finish()

    def test_controls(self):
        self.start(CORPUS / "controls")
        data = self.expect(b"52;c;")
        self.assertNotIn(b"\x1b]52", data)
        self.assertNotIn(b"\x1bPq", data)
        self.finish()


if __name__ == "__main__":
    unittest.main()
