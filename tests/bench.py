import json
import subprocess
import sys

result = json.loads(subprocess.check_output(["scripts/bench", "--json", *sys.argv[1:]]))
for group in ("stream", "prefix", "frame"):
    assert "behold" in result[group]
    for samples in result[group].values():
        assert len(samples) >= 11
        assert all(s["ms"] > 0 for s in samples)
assert result["prefix"]["behold"][0]["bytes"] > 45 * 64
if "--baseline" not in sys.argv:
    for tool in ("behold", "less"):
        assert len(result["interactive"][tool]["search_ms"]) >= 20
        assert result["size"][tool]["stripped_bytes"] > 0
