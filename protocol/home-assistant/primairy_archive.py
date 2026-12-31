"""Append ESPHome diagnostics to a bounded JSON Lines archive."""

import argparse
from datetime import datetime, timezone
import fcntl
import json
from pathlib import Path
import re

MAX_BYTES = 256 * 1024
BACKUPS = 3
RECORD = re.compile(r"(unhandled|checksum|truncated|escape|length|unframed)\.([0-9]{1,10})\.([0-9A-F]{2,512})")
KNOWN = {
    "7E04808400": "ack",
    "7E060300000900": "startup_query",
    "7E068300008900": "startup_reply",
}


def archive(directory, record, max_bytes=MAX_BYTES):
    match = RECORD.fullmatch(record)
    if not match or len(match[3]) % 2:
        raise ValueError("Invalid Primairy diagnostic")
    kind, skipped, raw = match.groups()
    if kind == "unhandled":
        if raw.startswith("7E220103"):
            kind = "startup_status"
        else:
            kind = KNOWN.get(raw, kind)
    row = json.dumps({
        "time": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "kind": kind,
        "skipped": int(skipped),
        "hex": bytes.fromhex(raw).hex(" ").upper(),
    }, separators=(",", ":")).encode() + b"\n"
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    current = directory / "primairy-rx.jsonl"

    def rotated(index):
        return current.with_name(f"{current.name}.{index}")

    with (directory / ".primairy.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        if current.exists() and current.stat().st_size + len(row) > max_bytes:
            for index in range(BACKUPS, 1, -1):
                if rotated(index - 1).exists():
                    rotated(index - 1).replace(rotated(index))
            current.replace(rotated(1))
        with current.open("ab") as stream:
            stream.write(row)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("record", help="kind.skipped.hex from the ESPHome receiver")
    args = parser.parse_args()
    try:
        archive(Path("/config/primairy-diagnostics"), args.record)
    except ValueError as exc:
        parser.error(str(exc))
