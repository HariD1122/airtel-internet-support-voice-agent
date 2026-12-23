"""Read settings from .env. Values are never printed."""
import pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
_v = dict(l.split("=", 1) for l in (ROOT / ".env").read_text(encoding="utf-8").splitlines() if "=" in l and not l.startswith("#"))

def env(name, required=True):
    v = _v.get(name, "").strip()
    if required and not v:
        raise SystemExit(f"{name} is empty in .env")
    return v
