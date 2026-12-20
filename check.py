"""Exercise the documented CLI with a real fixture and targeted edge cases."""

import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent


def invoke(path):
    return subprocess.run([sys.executable, "-X", "utf8", "app.py", str(path), "--json"], cwd=ROOT,
                          text=True, capture_output=True, encoding="utf-8", timeout=15)


def rejects(payload):
    with TemporaryDirectory() as temporary:
        path = Path(temporary) / "bad.json"
        path.write_text(json.dumps(payload), encoding="utf-8")
        result = invoke(path)
        assert result.returncode == 2 and "error:" in result.stderr.lower(), result


sample = invoke("sample.json")
assert sample.returncode == 0, sample.stderr
report = json.loads(sample.stdout)
rejects([])

from core import analyze

assert report["story_order"] == ["Docks", "Alley", "Cafe", "Ferry"]
a, b, c = report["handoffs"]
assert [entry["item"] for entry in a["mismatches"]] == ["Jules coat", "Map"]
assert a["untracked"] == [{"group": "props", "item": "Lantern", "before": "lit", "after": None}]
assert b["reset"] == "Next morning" and not b["mismatches"] and not b["untracked"]
assert not c["reset"] and not c["mismatches"] and not c["untracked"]
one = {"id": "Single", "story_order": 1, "start": {}, "end": {}}
assert analyze({"scenes": [one]})["handoffs"] == []
rejects({"scenes": [one, dict(one, id="Second")]})
rejects({"scenes": [dict(one, start={"props": {"Map": None}})]})

print("Synthetic sample and edge cases passed.")

root = Path(__file__).resolve().parent
with TemporaryDirectory() as directory:
    path = Path(directory) / "case.json"
    data = json.loads((root / "sample.json").read_text(encoding="utf-8"))
    data.update({'scenes': [{'id': 'S1', 'story_order': 1, 'start': {}, 'end': {'props': {'cap': 'on'}}}, {'id': 'S2', 'story_order': 2, 'start': {}, 'end': {'props': {'cap': 'on'}}}]})
    path.write_text(json.dumps(data), encoding="utf-8-sig")
    args = [sys.executable, "app.py"] + [str(path)]
    text = subprocess.check_output(args, cwd=root, timeout=30)
    assert b"Review scenes:" in text
    args.append("--json")
    actual = json.loads(subprocess.check_output(args, cwd=root, timeout=30))
    assert actual["review_scenes"] == ['S2'], actual

    data.update({'scenes': []})
    path.write_text(json.dumps(data), encoding="utf-8")
    bad = subprocess.run(args, cwd=root, capture_output=True, timeout=30)
    assert bad.returncode == 2 and bad.stderr and not bad.stdout, bad
print("review_scenes and input validation passed.")
