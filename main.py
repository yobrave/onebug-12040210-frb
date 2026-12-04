"""Fridge Raid Breakfast entry writer.

Reads the recipe text that sits next to this file and writes the same bytes
to the sandbox output directory, refusing anything the gate would refuse.
"""

from pathlib import Path
import hashlib
import json
import os

TEXT_NAME = "entry.txt"
CHAR_LIMIT = 1000


def source_path():
    return Path(__file__).resolve().parent / TEXT_NAME


def read_recipe(path):
    body = path.read_bytes().decode("utf-8")
    if not body.strip():
        raise ValueError("the recipe text is blank")
    if len(body) > CHAR_LIMIT:
        raise ValueError("recipe text is %d characters, the gate allows %d" % (len(body), CHAR_LIMIT))
    return body


def output_path():
    chosen = os.environ.get("MAKEFUN_OUTPUT_DIR")
    folder = Path(chosen) if chosen else Path(__file__).resolve().parent / "out"
    folder.mkdir(parents=True, exist_ok=True)
    return folder / TEXT_NAME


def write_and_confirm(body, target):
    payload = body.encode("utf-8")
    target.write_bytes(payload)
    echoed = target.read_bytes()
    if echoed != payload:
        raise ValueError("the written file does not read back byte for byte")
    if echoed.decode("utf-8") != body:
        raise ValueError("the written file does not decode back to the same text")
    return hashlib.sha256(echoed).hexdigest(), len(echoed)


def main():
    try:
        body = read_recipe(source_path())
        target = output_path()
        digest, written = write_and_confirm(body, target)
    except Exception as trouble:
        print(json.dumps({"status": "error", "detail": "%s: %s" % (type(trouble).__name__, trouble)}))
        return 1
    print(json.dumps({
        "status": "written",
        "path": str(target),
        "characters": len(body),
        "bytes": written,
        "sha256": digest,
    }))
    return 0


raise SystemExit(main())
