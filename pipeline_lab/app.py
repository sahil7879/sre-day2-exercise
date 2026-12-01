import json
import os
from pathlib import Path

root = Path(__file__).resolve().parent


def load_settings():
    settings = json.loads((root / "settings.json").read_text(encoding="utf-8"))
    timeout = settings["timeout_seconds"]
    if type(timeout) is not int or timeout < 1:
        raise ValueError("timeout_seconds must be a positive integer")
    if not isinstance(settings["message"], str) or not settings["message"]:
        raise ValueError("message must be a non-empty string")
    return settings


if __name__ == "__main__":
    settings = load_settings()
    output = {
        "status": "ok",
        "release": (root / "VERSION").read_text(encoding="utf-8").strip(),
        "environment": os.environ.get("DEPLOY_ENV", "unset"),
        "message": settings["message"],
    }
    print(json.dumps(output))
