"""makoyo e8b0140b - writes one system-prompt line that fixes a coding-agent failure mode."""
import json
import os
import sys
from pathlib import Path

LINE_LIMIT = 200
MAX_SOURCE_BYTES = 4096
RECEIPT_STAMP = "onebug-12081120-makoyo"


def read_candidate(repo_dir):
    source = repo_dir / "entry.txt"
    if source.stat().st_size > MAX_SOURCE_BYTES:
        raise SystemExit("entry.txt is far larger than a one-liner should be")
    return source.read_bytes().decode("utf-8").strip()


def inspect_candidate(text):
    faults = []
    if len(text) < 1:
        faults.append("empty-line")
    if len(text) > LINE_LIMIT:
        faults.append("over-limit:%d" % len(text))
    if not text.strip():
        faults.append("whitespace-only")
    return faults


def publish(text, target_dir):
    target_dir.mkdir(parents=True, exist_ok=True)
    artifact = target_dir / "entry.txt"
    with open(artifact, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    return artifact


def verify_roundtrip(artifact, text):
    if artifact.read_bytes().decode("utf-8").strip() != text:
        raise SystemExit("roundtrip mismatch: artifact diverges from source")
    return artifact.stat().st_size


def main():
    repo_dir = Path(__file__).resolve().parent
    line = read_candidate(repo_dir)
    faults = inspect_candidate(line)
    if faults:
        print(json.dumps({"verdict": "invalid", "faults": faults, "stamp": RECEIPT_STAMP}))
        return 2
    target_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "out")
    artifact = publish(line, target_dir)
    size = verify_roundtrip(artifact, line)
    print(json.dumps({"verdict": "valid", "chars": len(line), "bytes": size, "stamp": RECEIPT_STAMP}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
