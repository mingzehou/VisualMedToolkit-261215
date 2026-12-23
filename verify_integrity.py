#!/usr/bin/env python3
"""Read-only checker for SHA256SUMS: "<64 hex><2 spaces><relative UTF-8 path>"."""
import hashlib, re, sys
from pathlib import Path

LINE = re.compile(r"^([0-9a-fA-F]{64})  (.+)$")
CHUNK = 1 << 20


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        while block := fh.read(CHUNK):
            h.update(block)
    return h.hexdigest()


def main() -> int:
    root = Path(__file__).resolve().parent
    try:
        text = (root / "SHA256SUMS").read_bytes().decode("utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        print(f"FAIL cannot read SHA256SUMS: {exc}")
        return 1
    bad, seen, count = [], set(), 0
    for no, line in enumerate(text.splitlines(), 1):
        m = LINE.match(line)
        if not m:
            bad.append(f"line {no}: malformed entry")
            continue
        wanted, rel = m.group(1).lower(), m.group(2)
        parts = rel.split("/")
        if "/" in rel[0] or "\\" in rel or ":" in rel or rel != rel.strip() \
                or any(p in ("", ".", "..") for p in parts):
            bad.append(f"line {no}: unsafe path {rel!r}")
            continue
        if rel in seen:
            bad.append(f"line {no}: duplicate path {rel!r}")
            continue
        seen.add(rel)
        try:
            target = (root / rel).resolve(strict=True)
        except OSError:
            bad.append(f"{rel}: missing or unresolvable")
            continue
        if not target.is_relative_to(root) or not target.is_file():
            bad.append(f"{rel}: escapes root or is not a regular file")
            continue
        try:
            if digest(target) != wanted:
                bad.append(f"{rel}: sha256 mismatch")
            else:
                count += 1
        except OSError as exc:
            bad.append(f"{rel}: unreadable ({exc})")
    if not seen:
        bad.append("manifest lists no usable entries")
    for item in bad:
        print(f"FAIL {item}")
    if bad:
        return 1
    print(f"OK {count}")
    return 0


sys.exit(main())
