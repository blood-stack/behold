"""Regenerating a corpus must produce identical contents and metadata."""
import hashlib
import json
import subprocess
import tempfile
from pathlib import Path


with tempfile.TemporaryDirectory() as directory:
    out = Path(directory)
    command = ["scripts/fixtures", str(out)]
    first = subprocess.check_output(command)
    assert subprocess.check_output(command) == first
    manifest = json.loads(first)
    assert manifest == json.loads((out / "manifest.json").read_text())
    assert len(manifest) >= 45
    for name, meta in manifest.items():
        data = (out / name).read_bytes()
        assert len(data) == meta["bytes"]
        assert hashlib.sha256(data).hexdigest() == meta["sha256"]
        assert data.count(b"\n") + int(bool(data) and data[-1:] != b"\n") == meta["lines"]
    assert manifest["huge.py"]["bytes"] == 128 * 1024**2
    assert manifest["huge.py"]["lines"] == 2**21
    assert (out / "split.txt").read_bytes()[65535:65538] == "中".encode()
