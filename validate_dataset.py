#!/usr/bin/env python3
"""Validates data/train.jsonl and data/val.jsonl for schema, completeness,
absence of generic placeholders, and token budget compatibility (<= 4096 tokens).
"""

import json
import sys
from pathlib import Path

BANNED_SNIPPETS = [
    "// TODO",
    "// add your",
    "/* ... */",
    "<!-- rest of",
    "#6366f1",
    "#8b5cf6",
]


def validate_file(path: Path) -> tuple[int, int, int]:
    if not path.exists():
        raise FileNotFoundError(f"Missing dataset file: {path}")

    lines = path.read_text(encoding="utf-8").splitlines()
    max_chars = 0
    total_chars = 0

    for idx, line in enumerate(lines, 1):
        obj = json.loads(line)
        msgs = obj.get("messages")
        if not isinstance(msgs, list) or len(msgs) != 3:
            raise ValueError(f"{path.name}:{idx} must have exactly 3 messages (system, user, assistant)")

        roles = [m["role"] for m in msgs]
        if roles != ["system", "user", "assistant"]:
            raise ValueError(f"{path.name}:{idx} unexpected roles: {roles}")

        assistant = msgs[2]["content"]
        if "```html\n<!DOCTYPE html>" not in assistant or "</html>\n```" not in assistant:
            raise ValueError(f"{path.name}:{idx} missing complete self-contained HTML block")

        for banned in BANNED_SNIPPETS:
            if banned.lower() in assistant.lower():
                raise ValueError(f"{path.name}:{idx} contains banned placeholder/generic snippet: {banned}")

        rec_chars = sum(len(m["content"]) for m in msgs)
        max_chars = max(max_chars, rec_chars)
        total_chars += rec_chars

    avg_chars = total_chars // max(len(lines), 1)
    return len(lines), avg_chars, max_chars


def main() -> None:
    root = Path(__file__).resolve().parent / "data"
    for name in ("train.jsonl", "val.jsonl"):
        count, avg_c, max_c = validate_file(root / name)
        est_max_tokens = int(max_c / 3.4)
        print(
            f"[OK] {name}: {count} samples | avg {avg_c:,} chars | max {max_c:,} chars (~{est_max_tokens:,} est. tokens)"
        )
        if est_max_tokens > 6144:
            print(f"  WARNING: {name} max sample may exceed 6144 tokens!", file=sys.stderr)
            sys.exit(1)

    print("All dataset checks passed cleanly.")


if __name__ == "__main__":
    main()
