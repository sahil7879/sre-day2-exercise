import json
import subprocess
import sys
from pathlib import Path

root, expected_version, expected_environment, expected_message = sys.argv[1:]
root = Path(root)
active = (root / "CURRENT").read_text(encoding="utf-8").strip()
if active != expected_version:
    raise SystemExit(
        f"Wrong active release: expected {expected_version}, got {active}"
    )

deployed_app = root / "releases" / active / "app.py"
result = subprocess.run(
    [sys.executable, str(deployed_app)],
    check=True,
    capture_output=True,
    text=True,
    timeout=5,
)
observed = json.loads(result.stdout)
expected = {
    "status": "ok",
    "release": expected_version,
    "environment": expected_environment,
    "message": expected_message,
}
if observed != expected:
    raise SystemExit(f"Smoke failed: expected {expected}; received {observed}")
print(f"Smoke passed: {expected_version} in {expected_environment}")
