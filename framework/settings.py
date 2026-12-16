from __future__ import annotations

import os
import pathlib
from dataclasses import dataclass

ROOT = pathlib.Path(__file__).resolve().parent.parent


def _load_dotenv() -> dict[str, str]:
    path = ROOT / ".env"
    if not path.is_file():
        return {}
    result: dict[str, str] = {}
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        result[key.strip()] = value.strip().strip('"').strip("'")
    return result


@dataclass(frozen=True)
class Settings:
    base_url: str
    admin_user: str
    admin_pass: str
    tenant_id: int
    timeout: float


def load_settings() -> Settings:
    env = _load_dotenv()
    env.update({k: v for k, v in os.environ.items() if k.startswith("AUTOTEST_")})
    return Settings(
        base_url=env.get("AUTOTEST_BASE_URL", "http://127.0.0.1:48080").rstrip("/"),
        admin_user=env.get("AUTOTEST_ADMIN_USER", "admin"),
        admin_pass=env.get("AUTOTEST_ADMIN_PASS", "admin123"),
        tenant_id=int(env.get("AUTOTEST_TENANT_ID", "1")),
        timeout=float(env.get("AUTOTEST_TIMEOUT", "15")),
    )


SETTINGS = load_settings()
