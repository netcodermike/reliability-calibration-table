from pathlib import Path
import json
import subprocess
import sys
from tempfile import TemporaryDirectory

root = Path(__file__).resolve().parent
spec = json.loads((root / "check.json").read_text(encoding="utf-8"))
command = [sys.executable if item == "{python}" else item for item in spec["command"]]
result = subprocess.run([*command, "sample.json"], cwd=root, check=True, capture_output=True, text=True)
report = json.loads(result.stdout)
assert all(report[key] == value for key, value in spec["expected"].items()), report
invalid = subprocess.run([*command, "check.json"], cwd=root, capture_output=True, text=True)
assert invalid.returncode == 2 and invalid.stderr, "Malformed input was accepted"
def verify(payload, valid=True):
    with TemporaryDirectory() as tmp:
        fixture = Path(tmp) / "regression.json"
        fixture.write_text(json.dumps(payload), encoding="utf-8")
        result = subprocess.run([*command, str(fixture)], cwd=root, capture_output=True, text=True)
    assert result.returncode == (0 if valid else 2), result.stderr
    if valid:
        return json.loads(result.stdout)


calibration = verify({"bins": 100, "predictions": [[0.29, 1], [1, 0]]})
assert calibration["bins"][0]["lower"] == 0.29, calibration
assert calibration["bins"][1]["upper"] == 1, calibration
assert calibration["outcomeRate"] == 0.5 and calibration["baselineBrier"] == 0.25, calibration
print("Sample, invalid input and regression checks passed.")
