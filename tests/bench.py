"""Check saved evidence, or collect a new sample set when called without a file."""
import json
from pathlib import Path
import subprocess
import sys

result = json.loads(Path(sys.argv[1]).read_bytes() if len(sys.argv) == 2
                    else subprocess.check_output(["scripts/bench", "--json"]))
for group in ("stream", "prefix", "frame"):
    assert "behold" in result[group]
    for samples in result[group].values():
        assert len(samples) >= 11
        assert all(s["ms"] > 0 for s in samples)
assert result["prefix"]["behold"][0]["bytes"] > 45 * 64
if result["interactive"]["behold"]:
    for tool in ("behold", "less"):
        for action in ("search_ms", "page_ms", "eof_ms"):
            assert len(result["interactive"][tool][action]) >= 21
        assert result["small_frame"][tool][0]["ms"] > 0
        assert result["size"][tool]["stripped_bytes"] > 0
    assert all(s["rchar"] < 128 * 1024**2 for s in result["frame"]["behold"])
    for tool in ("behold", "bat", "batcat"):
        assert len(result["full"][tool]) >= 11
        assert all(s["bytes"] == 16384 for s in result["external_cut"][tool])
