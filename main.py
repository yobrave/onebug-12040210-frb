"""Stage the Fridge Raid Breakfast entry for the make.fun gate scorer."""
import json
import os
import shutil
from pathlib import Path

GATE_MIN, GATE_MAX = 1, 1000
HERE = Path(__file__).resolve().parent


def checks(text):
    return {
        "nonempty": bool(text.strip()),
        "within_limit": GATE_MIN <= len(text) <= GATE_MAX,
    }


def stage():
    src = HERE / "entry.txt"
    raw = src.read_text(encoding="utf-8")
    audit = checks(raw)
    audit["chars"] = len(raw)
    audit["seed_words"] = len(raw.split())
    if not all(audit.values()):
        return {"ok": False, "audit": audit}
    dest_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "out")
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest = dest_dir / "entry.txt"
    shutil.copyfile(src, dest)
    return {"ok": True, "audit": audit, "staged": str(dest)}


receipt = stage()
print(json.dumps(receipt, ensure_ascii=True))
raise SystemExit(0 if receipt["ok"] else 1)
