#!/usr/bin/env python3
"""Strict Validator for 100% Real-Website Dataset (train.jsonl & val.jsonl).

Enforces:
1. Valid ChatML JSONL schema (system / user / assistant) + [MODE: PROFESSIONAL|CRAZY] tag.
2. Strictly real-website provenance (SOURCE: url=... domain=...).
3. ZERO domain/URL overlap between train.jsonl and val.jsonl.
4. ZERO duplicate or near-duplicate samples (5-gram Jaccard similarity < 0.50).
5. Token budget compatibility (<= 6144 est. tokens).
"""

import json
import re
import sys
from pathlib import Path

MAX_JACCARD = 0.50
MAX_EST_TOKENS = 6144


def token_ngrams(text: str, n: int = 5) -> set[tuple[str, ...]]:
    toks = re.findall(r"[a-zA-Z0-9_#-]+", text.lower())
    return set(zip(*(toks[i:] for i in range(n)))) if len(toks) >= n else set()


def jaccard(a: set, b: set) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def check_file(path: Path) -> list[dict]:
    if not path.exists():
        raise FileNotFoundError(f"Missing {path}")

    recs = []
    for idx, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        obj = json.loads(line)
        msgs = obj.get("messages")
        if not isinstance(msgs, list) or len(msgs) != 3:
            raise ValueError(f"{path.name}:{idx} must have 3 messages")
        if [m["role"] for m in msgs] != ["system", "user", "assistant"]:
            raise ValueError(f"{path.name}:{idx} invalid role order")

        user_msg = msgs[1]["content"]
        asst = msgs[2]["content"]

        m_mode = re.match(r"^\[MODE: (PROFESSIONAL|CRAZY)\]", user_msg)
        if not m_mode:
            raise ValueError(f"{path.name}:{idx} missing [MODE: PROFESSIONAL|CRAZY]")
        mode = m_mode.group(1)

        m_src = re.search(r"SOURCE:\s*url=(\S+)\s+domain=(\S+)\s+mode=(\S+)", asst)
        if not m_src:
            raise ValueError(f"{path.name}:{idx} missing real-website SOURCE provenance header")
        url, domain, src_mode = m_src.groups()
        if src_mode != mode:
            raise ValueError(f"{path.name}:{idx} mode mismatch: {mode} vs {src_mode}")

        est_tokens = int(sum(len(m["content"]) for m in msgs) / 3.4)
        if est_tokens > MAX_EST_TOKENS:
            raise ValueError(f"{path.name}:{idx} ({domain}) exceeds {MAX_EST_TOKENS} tokens ({est_tokens})")

        recs.append({
            "split": path.name,
            "url": url,
            "domain": domain,
            "mode": mode,
            "est_tokens": est_tokens,
            "ngrams": token_ngrams(asst, n=5),
        })
    return recs


def main() -> None:
    data_dir = Path(__file__).resolve().parent / "data"
    train_recs = check_file(data_dir / "train.jsonl")
    val_recs = check_file(data_dir / "val.jsonl")
    all_recs = train_recs + val_recs

    # 1. Zero domain overlap between train and val, and unique URLs overall
    train_domains = {r["domain"] for r in train_recs}
    val_domains = {r["domain"] for r in val_recs}
    overlap = train_domains & val_domains
    if overlap:
        raise ValueError(f"Domain leakage between train and val: {overlap}")

    seen_urls = set()
    for r in all_recs:
        if r["url"] in seen_urls:
            raise ValueError(f"Duplicate reference URL: {r['url']}")
        seen_urls.add(r["url"])

    # 2. Strict anti-copy-paste pairwise similarity check
    max_sim = 0.0
    max_pair = ("", "")
    for i in range(len(all_recs)):
        for j in range(i + 1, len(all_recs)):
            sim = jaccard(all_recs[i]["ngrams"], all_recs[j]["ngrams"])
            if sim > max_sim:
                max_sim = sim
                max_pair = (all_recs[i]["domain"], all_recs[j]["domain"])
            if sim >= MAX_JACCARD:
                raise ValueError(
                    f"Near-duplicate detected ({sim:.1%} >= {MAX_JACCARD:.0%}): "
                    f"{all_recs[i]['domain']} <-> {all_recs[j]['domain']}"
                )

    print(f"[PASS] train.jsonl: {len(train_recs)} unique websites | val.jsonl: {len(val_recs)} unique held-out websites")
    print(f"[PASS] Domain overlap: 0 | Max pairwise 5-gram similarity: {max_sim:.1%} ({max_pair[0]} vs {max_pair[1]})")
    print(f"[PASS] Modes: PROFESSIONAL={sum(r['mode']=='PROFESSIONAL' for r in all_recs)}, CRAZY={sum(r['mode']=='CRAZY' for r in all_recs)}")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"[FAIL] {exc}", file=sys.stderr)
        sys.exit(1)
