"""Load the project's simple KEY=VALUE configuration on Windows and macOS."""
import os
from pathlib import Path

ENV_PATH = Path(__file__).with_name(".env")
if ENV_PATH.exists():
    for line in ENV_PATH.read_text(encoding="utf-8-sig").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key, value = key.strip(), value.strip()
        if value and value[0] in "\"'" and value[-1] == value[0]:
            value = value[1:-1]
        if key.isidentifier():
            os.environ.setdefault(key, value)

TENCENT_SECRET_ID = os.getenv("TENCENT_SECRET_ID", "")
TENCENT_SECRET_KEY = os.getenv("TENCENT_SECRET_KEY", "")
TENCENT_REGION = os.getenv("TENCENT_REGION", "ap-guangzhou")
FACE_GROUP_ID = os.getenv("FACE_GROUP_ID", "Normal")
FACE_LIVENESS_ENABLED = os.getenv("FACE_LIVENESS_ENABLED", "false").lower() in {"1", "true", "yes", "on"}
FACE_LIVENESS_MIN_SCORE = float(os.getenv("FACE_LIVENESS_MIN_SCORE", "40"))
