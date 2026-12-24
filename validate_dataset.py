#!/usr/bin/env python3
"""ULTRA-STRICT Validator for AURA-3D v2 Dataset.

Enforces:
1. Valid ChatML JSONL schema (system / user / assistant) + explicit [MODE: PROFESSIONAL|CRAZY] tag.
2. Zero duplicate or near-duplicate HTML across ALL samples (train-train, val-val, train-val)
   via 5-gram Jaccard similarity (< 0.50).
3. Unique palette names (zero repeated color schemes).
4. Valid semantic HTML5 structure via Python's html.parser (balanced critical tags).
5. Runtime sanity for Three.js & GSAP (render loop, lights for PBR materials, ScrollTrigger registration).
6. Mode restraint: PROFESSIONAL mode must have <= 4 GSAP calls & no WebGL scroll-hijacking;
   CRAZY mode must use Three.js WebGL or GSAP ScrollTrigger choreography.
7. Zero slop / hallucinated packages / generic AI purple defaults.
"""

import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

BANNED_SNIPPETS = [
    "// TODO",
    "// add your",
    "/* ... */",
    "<!-- rest of",
    "#6366f1",
    "#8b5cf6",
    "drei-three-glb-loader",
    "assets/your-model.glb",
    "npm install",
]

MAX_JACCARD = 0.50
MAX_EST_TOKENS = 6144


class StructuralHTMLChecker(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.tags: set[str] = set()
        self.open_stack: list[str] = []
        self.errors: list[str] = []
        self.void_tags = {"meta", "link", "br", "hr", "img", "input", "source", "area", "base", "col", "embed", "param", "track", "wbr", "circle", "rect", "path", "line", "stop"}

    def handle_starttag(self, tag: str, attrs) -> None:
        t = tag.lower()
        self.tags.add(t)
        if t not in self.void_tags:
            self.open_stack.append(t)

    def handle_endtag(self, tag: str) -> None:
        t = tag.lower()
        if t in self.void_tags:
            return
        if t in self.open_stack:
            while self.open_stack and self.open_stack[-1] != t:
                self.open_stack.pop()
            if self.open_stack:
                self.open_stack.pop()
        else:
            self.errors.append(f"Unexpected closing tag </{t}>")


def extract_html(assistant_text: str) -> str:
    m = re.search(r"```html\n(.*?)\n```", assistant_text, re.S)
    if not m:
        raise ValueError("Missing ```html ... ``` code block")
    return m.group(1)


def token_ngrams(text: str, n: int = 5) -> set[tuple[str, ...]]:
    toks = re.findall(r"[a-zA-Z0-9_#-]+", text.lower())
    return set(zip(*(toks[i:] for i in range(n)))) if len(toks) >= n else set()


def jaccard(a: set, b: set) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def load_and_check_file(path: Path) -> list[dict]:
    if not path.exists():
        raise FileNotFoundError(f"Missing dataset file: {path}")

    records = []
    for idx, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        obj = json.loads(line)
        msgs = obj.get("messages")
        if not isinstance(msgs, list) or len(msgs) != 3:
            raise ValueError(f"{path.name}:{idx} must have 3 messages")
        if [m["role"] for m in msgs] != ["system", "user", "assistant"]:
            raise ValueError(f"{path.name}:{idx} invalid role order")

        user_msg = msgs[1]["content"]
        assistant = msgs[2]["content"]

        mode_match = re.match(r"^\[MODE: (PROFESSIONAL|CRAZY)\]", user_msg)
        if not mode_match:
            raise ValueError(f"{path.name}:{idx} user prompt missing [MODE: PROFESSIONAL|CRAZY] prefix")
        mode = mode_match.group(1)

        meta_match = re.search(r"id=(\S+)\s+mode=(\S+)\s+palette=(\S+)", assistant)
        if not meta_match:
            raise ValueError(f"{path.name}:{idx} missing AURA-3D-META header")
        rec_id, rec_mode, palette = meta_match.groups()
        if rec_mode != mode:
            raise ValueError(f"{path.name}:{idx} mode mismatch: user={mode} vs assistant={rec_mode}")

        for banned in BANNED_SNIPPETS:
            if banned.lower() in assistant.lower():
                raise ValueError(f"{path.name}:{idx} ({rec_id}) contains banned slop: {banned}")

        html = extract_html(assistant)
        if not html.lstrip().startswith("<!DOCTYPE html>") or "</html>" not in html:
            raise ValueError(f"{path.name}:{idx} ({rec_id}) incomplete HTML5 document")

        # Parse HTML structure (strip <script> bodies first so JS '<' comparisons aren't misread as tags)
        html_no_script = re.sub(r"<script\b[^>]*>.*?</script>", "<script></script>", html, flags=re.S | re.I)
        checker = StructuralHTMLChecker()
        checker.feed(html_no_script)
        required_tags = {"html", "head", "title", "style", "body", "script"}
        missing_tags = required_tags - checker.tags
        if missing_tags:
            raise ValueError(f"{path.name}:{idx} ({rec_id}) missing required HTML5 tags: {missing_tags}")
        if "main" not in checker.tags and "section" not in checker.tags:
            raise ValueError(f"{path.name}:{idx} ({rec_id}) missing semantic <main> or <section>")
        if checker.errors:
            raise ValueError(f"{path.name}:{idx} ({rec_id}) HTML structure errors: {checker.errors[:3]}")

        # Three.js & GSAP runtime sanity checks
        uses_three = "from 'three'" in html or 'from "three"' in html
        if uses_three:
            for req in ("WebGLRenderer", "requestAnimationFrame", "renderer.render("):
                if req not in html:
                    raise ValueError(f"{path.name}:{idx} ({rec_id}) uses Three.js but is missing `{req}`")
            if ("MeshStandardMaterial" in html or "MeshPhysicalMaterial" in html) and "Light(" not in html:
                raise ValueError(f"{path.name}:{idx} ({rec_id}) uses PBR material without any Three.js Light")

        if "ScrollTrigger" in html and "gsap.registerPlugin(ScrollTrigger)" not in html:
            raise ValueError(f"{path.name}:{idx} ({rec_id}) references ScrollTrigger without gsap.registerPlugin")

        # Mode compliance checks
        gsap_calls = len(re.findall(r"\bgsap\.(?:to|from|fromTo|timeline)\(", html))
        if mode == "PROFESSIONAL":
            if uses_three:
                raise ValueError(f"{path.name}:{idx} ({rec_id}) PROFESSIONAL mode should not use heavy Three.js WebGL")
            if gsap_calls > 4:
                raise ValueError(f"{path.name}:{idx} ({rec_id}) PROFESSIONAL mode has too many GSAP calls ({gsap_calls} > 4)")
        else:
            if not uses_three and "ScrollTrigger" not in html:
                raise ValueError(f"{path.name}:{idx} ({rec_id}) CRAZY mode must use Three.js WebGL or GSAP ScrollTrigger")

        est_tokens = int(sum(len(m["content"]) for m in msgs) / 3.4)
        if est_tokens > MAX_EST_TOKENS:
            raise ValueError(f"{path.name}:{idx} ({rec_id}) exceeds {MAX_EST_TOKENS} est. tokens ({est_tokens})")

        records.append({
            "split": path.name,
            "id": rec_id,
            "mode": mode,
            "palette": palette,
            "est_tokens": est_tokens,
            "ngrams": token_ngrams(html, n=5),
        })

    return records


def main() -> None:
    data_dir = Path(__file__).resolve().parent / "data"
    train_recs = load_and_check_file(data_dir / "train.jsonl")
    val_recs = load_and_check_file(data_dir / "val.jsonl")
    all_recs = train_recs + val_recs

    # 1. Enforce strictly unique IDs and unique palettes
    seen_ids = set()
    seen_palettes = set()
    for r in all_recs:
        if r["id"] in seen_ids:
            raise ValueError(f"Duplicate template ID: {r['id']}")
        seen_ids.add(r["id"])
        if r["palette"] in seen_palettes:
            raise ValueError(f"Duplicate color palette across samples: {r['palette']} ({r['id']})")
        seen_palettes.add(r["palette"])

    # 2. Enforce zero copy-paste across EVERY pair (train-train, val-val, train-val)
    max_sim = 0.0
    max_pair = ("", "")
    for i in range(len(all_recs)):
        for j in range(i + 1, len(all_recs)):
            sim = jaccard(all_recs[i]["ngrams"], all_recs[j]["ngrams"])
            if sim > max_sim:
                max_sim = sim
                max_pair = (all_recs[i]["id"], all_recs[j]["id"])
            if sim >= MAX_JACCARD:
                raise ValueError(
                    f"Copy-paste / near-duplicate detected ({sim:.2%} >= {MAX_JACCARD:.0%}): "
                    f"{all_recs[i]['id']} ({all_recs[i]['split']}) <-> {all_recs[j]['id']} ({all_recs[j]['split']})"
                )

    print(f"[PASS] train.jsonl: {len(train_recs)} unique samples | val.jsonl: {len(val_recs)} unique held-out samples")
    print(f"[PASS] Unique palettes: {len(seen_palettes)}/{len(all_recs)} | Max pairwise 5-gram similarity: {max_sim:.1%} ({max_pair[0]} vs {max_pair[1]})")
    print(f"[PASS] Modes: PROFESSIONAL={sum(r['mode']=='PROFESSIONAL' for r in all_recs)}, CRAZY={sum(r['mode']=='CRAZY' for r in all_recs)}")
    print("All strict v2 quality, HTML5 structure, mode-restraint, and uniqueness gates PASSED.")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"[FAIL] {exc}", file=sys.stderr)
        sys.exit(1)
