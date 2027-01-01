"""Seed a new instance from a private runtime variable, then exec upstream."""
import base64
import json
import os
from pathlib import Path
import sys


def initialize(data_dir: Path, encoded: str | None) -> bool:
    data_dir.mkdir(parents=True, exist_ok=True)
    path = data_dir / "config.json"
    if path.exists():
        return False
    if not encoded:
        raise RuntimeError("NIM_BOOTSTRAP_B64 is required for a new instance")
    raw = base64.b64decode(encoded, validate=True)
    cfg = json.loads(raw)
    if cfg.get("version") != 1:
        raise RuntimeError("Unsupported seed version")
    users = cfg.get("users", [])
    admins = [u for u in users if u.get("role") == "superuser"]
    keys = cfg.get("upstream", {}).get("nim_keys", [])
    if len(admins) != 1 or not keys:
        raise RuntimeError("Seed needs one superuser and NVIDIA keys")
    if cfg.get("client_auth", {}).get("mode") != "keyed" or not cfg["client_auth"].get("keys"):
        raise RuntimeError("Seed must require a client access key")
    if not any(k.get("enabled") and k.get("owner") == admins[0]["username"] for k in keys):
        raise RuntimeError("Superuser needs an enabled NVIDIA key")
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "wb") as handle:
        handle.write(raw)
        handle.flush()
        os.fsync(handle.fileno())
    return True


def read_seed_environment() -> str | None:
    encoded = os.environ.pop("NIM_BOOTSTRAP_B64", None)
    if encoded:
        return encoded
    parts = []
    for index in range(1, 33):
        part = os.environ.pop(f"NIM_BOOTSTRAP_PART_{index:02d}", None)
        if part is None:
            break
        parts.append(part)
    return "".join(parts) or None


if __name__ == "__main__":
    data_dir = Path(os.environ.get("DATA_DIR", "/data"))
    encoded = read_seed_environment()
    try:
        created = initialize(data_dir, encoded)
    except Exception as exc:
        # Never include exception values: malformed inputs can contain secrets.
        print("Bootstrap failed: " + type(exc).__name__, file=sys.stderr, flush=True)
        raise SystemExit(1)
    print("New configuration initialized" if created else "Existing configuration retained", flush=True)
    os.execv("/nim-proxy", ["/nim-proxy", *sys.argv[1:]])
