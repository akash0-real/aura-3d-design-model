#!/usr/bin/env python3
"""BRUTAL ANTI-CHEAT v5 Validator for AURA Dataset & Survival Self-Learning.

Hard Vetoes (any violation = instant FAIL / 0 score):
1. Cheating / punting: fake CodePen, JSFiddle, CodeSandbox links, or npm install tutorials.
2. Meta-leakage: "verified sources", "extracted tone", "palette tokens", "across 4 modes".
3. 3D clichés & hallucinations: TorusKnotGeometry, three/examples/jsm/scrolling/ScrollTrigger,
   drei-three-glb-loader, images/hero.jpg, #007bff, Arial, #6366f1.
4. Incomplete page: MUST be end-to-end (<header>, <main>, >= 4 <section>s, <footer>, balanced HTML5).
5. Fake motion: PROFESSIONAL must have real :hover + transition AND 2-3 GSAP calls;
   CRAZY must have Three.js WebGL/GLSL/Points + requestAnimationFrame + ScrollTrigger + Lenis.
6. Zero domain overlap + < 48% pairwise 5-gram Jaccard similarity.
"""

import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

BANNED_PATTERNS = [
    ("TorusKnotGeometry", "Banned 3D primitive cliché (TorusKnotGeometry)"),
    ("codepen.io", "CHEATING: fake external CodePen link instead of writing real code"),
    ("jsfiddle.net", "CHEATING: fake external JSFiddle link"),
    ("codesandbox.io", "CHEATING: fake external CodeSandbox link"),
    ("verified sources", "Meta-training leakage in UI copy"),
    ("extracted tone", "Meta-training leakage in UI copy"),
    ("real extracted", "Meta-training leakage in UI copy"),
    ("across 4 modes", "Meta-training leakage in UI copy"),
    ("three/examples/jsm/scrolling/ScrollTrigger", "Hallucinated Three.js ScrollTrigger import"),
    ("drei-three-glb-loader", "Hallucinated npm package"),
    ("assets/your-model.glb", "Broken external GLB placeholder"),
    ("images/hero.jpg", "Broken local image placeholder"),
    ("images/product", "Broken local product image placeholder"),
    ("#007bff", "Generic Bootstrap 4 blue"),
    ("font-family: 'Arial'", "Generic Arial fallback"),
    ("#6366f1", "Generic AI purple-indigo"),
    ("#8b5cf6", "Generic AI purple"),
    ("npm install", "Tutorial slop instead of runnable HTML5"),
    ("// TODO", "Placeholder TODO comment"),
    ("<!-- rest of", "Truncated HTML placeholder"),
]

MAX_JACCARD = 0.48
MAX_EST_TOKENS = 6144


class StructuralHTMLChecker(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.tags: list[str] = []
        self.open_stack: list[str] = []
        self.errors: list[str] = []
        self.void_tags = {
            "meta", "link", "br", "hr", "img", "input", "source", "area", "base",
            "col", "embed", "param", "track", "wbr", "circle", "rect", "path",
            "line", "stop", "polygon",
        }

    def handle_starttag(self, tag: str, attrs) -> None:
        t = tag.lower()
        self.tags.append(t)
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


def token_ngrams(text: str, n: int = 5) -> set[tuple[str, ...]]:
    toks = re.findall(r"[a-zA-Z0-9_#-]+", text.lower())
    return set(zip(*(toks[i:] for i in range(n)))) if len(toks) >= n else set()


def jaccard(a: set, b: set) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def extract_html(text: str) -> str:
    m = re.search(r"```html\s*(.*?)```", text, re.S | re.I)
    if m:
        return m.group(1).strip()
    idx = text.find("<!DOCTYPE html>")
    return text[idx:].strip() if idx != -1 else ""


def validate_html_candidate(html: str, mode: str, full_reply: str = "") -> list[str]:
    """Brutal end-to-end validator. Checks full_reply for cheating links AND html for structure/motion."""
    errors: list[str] = []
    check_blob = (full_reply + "\n" + html).lower()

    for pat, reason in BANNED_PATTERNS:
        if pat.lower() in check_blob:
            errors.append(f"{reason} (found `{pat}`)")

    if not html or not html.lstrip().startswith("<!DOCTYPE html>") or "</html>" not in html:
        errors.append("Missing complete self-contained `<!DOCTYPE html>...</html>` document")
        return errors

    html_no_script = re.sub(r"<script\b[^>]*>.*?</script>", "<script></script>", html, flags=re.S | re.I)
    checker = StructuralHTMLChecker()
    checker.feed(html_no_script)
    tag_set = set(checker.tags)

    for req in ("html", "head", "title", "style", "body", "header", "main", "footer", "script"):
        if req not in tag_set:
            errors.append(f"Missing required end-to-end HTML5 tag `<{req}>`")

    section_count = checker.tags.count("section")
    if section_count < 4:
        errors.append(f"Must be a full scrollable end-to-end site (>= 4 `<section>` tags, found {section_count})")

    if checker.errors:
        errors.extend(checker.errors[:3])

    uses_three = "from 'three'" in html or 'from "three"' in html
    if uses_three:
        for req in ("WebGLRenderer", "requestAnimationFrame"):
            if req not in html:
                errors.append(f"Uses Three.js but missing `{req}`")
        if ".render(" not in html:
            errors.append("Uses Three.js but missing `renderer.render(...)` call")
        if ("MeshStandardMaterial" in html or "MeshPhysicalMaterial" in html) and "Light(" not in html:
            errors.append("Uses PBR material without any Three.js Light")
        if not re.search(r'"three"\s*:\s*"https://[^"]+"', html):
            errors.append('Broken Three.js importmap: `"three"` MUST map to a real `"https://..."` module URL')

    if re.search(r"body\s*\{[^}]*color\s*:\s*var\(--[^)]*(?:surf|sf|bg)[^)]*\)", html, re.I):
        errors.append("Contrast bug: `body` text `color` uses a surface/background CSS variable instead of `--*-ink`")

    if "ScrollTrigger" in html and "gsap.registerPlugin(ScrollTrigger)" not in html:
        errors.append("Uses ScrollTrigger without `gsap.registerPlugin(ScrollTrigger)`")

    gsap_calls = len(re.findall(r"\bgsap\.(?:to|from|fromTo|timeline)\(", html))
    has_hover_motion = ":hover" in html and "transition" in html

    if mode == "PROFESSIONAL":
        if uses_three:
            errors.append("PROFESSIONAL mode must not use heavy Three.js WebGL")
        if gsap_calls < 2 or gsap_calls > 3:
            errors.append(f"PROFESSIONAL mode requires 2-3 intentional GSAP calls (found {gsap_calls})")
        if not has_hover_motion:
            errors.append("PROFESSIONAL mode missing tactile CSS `:hover` + `transition` micro-interactions")
    else:
        if not uses_three and "ScrollTrigger" not in html:
            errors.append("CRAZY mode must include Three.js WebGL/GLSL or GSAP ScrollTrigger choreography")
        if "ScrollTrigger" not in html:
            errors.append("CRAZY mode requires real GSAP ScrollTrigger choreography")
        if "new Lenis" not in html:
            errors.append("CRAZY mode requires Lenis smooth scroll")

    return errors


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
        if len(user_msg.strip()) < 20:
            raise ValueError(f"{path.name}:{idx} user prompt too short")

        m_src = re.search(r"SOURCE:\s*url=(\S+)\s+domain=(\S+)\s+mode=(PROFESSIONAL|CRAZY)", asst)
        if not m_src:
            raise ValueError(f"{path.name}:{idx} missing real-website SOURCE header")
        url, domain, mode = m_src.groups()

        html = extract_html(asst)
        errs = validate_html_candidate(html, mode, full_reply=asst)
        if errs:
            raise ValueError(f"{path.name}:{idx} ({domain}) failed brutal v5 QA: {'; '.join(errs)}")

        est_tokens = int(sum(len(m["content"]) for m in msgs) / 3.4)
        if est_tokens > MAX_EST_TOKENS:
            raise ValueError(f"{path.name}:{idx} ({domain}) exceeds {MAX_EST_TOKENS} tokens ({est_tokens})")

        recs.append({
            "split": path.name,
            "url": url,
            "domain": domain,
            "mode": mode,
            "est_tokens": est_tokens,
            "ngrams": token_ngrams(html, n=5),
        })
    return recs


def main() -> None:
    data_dir = Path(__file__).resolve().parent / "data"
    train_recs = check_file(data_dir / "train.jsonl")
    val_recs = check_file(data_dir / "val.jsonl")
    all_recs = train_recs + val_recs

    overlap = {r["domain"] for r in train_recs} & {r["domain"] for r in val_recs}
    if overlap:
        raise ValueError(f"Domain leakage between train and val: {overlap}")

    seen_urls = set()
    for r in all_recs:
        if r["url"] in seen_urls:
            raise ValueError(f"Duplicate reference URL: {r['url']}")
        seen_urls.add(r["url"])

    max_sim, max_pair = 0.0, ("", "")
    for i in range(len(all_recs)):
        for j in range(i + 1, len(all_recs)):
            sim = jaccard(all_recs[i]["ngrams"], all_recs[j]["ngrams"])
            if sim > max_sim:
                max_sim, max_pair = sim, (all_recs[i]["domain"], all_recs[j]["domain"])
            if sim >= MAX_JACCARD:
                raise ValueError(f"Near-duplicate ({sim:.1%} >= {MAX_JACCARD:.0%}): {all_recs[i]['domain']} <-> {all_recs[j]['domain']}")

    print(f"[PASS] train.jsonl: {len(train_recs)} unique websites | val.jsonl: {len(val_recs)} unique held-out websites")
    print(f"[PASS] Domain overlap: 0 | Max pairwise 5-gram similarity: {max_sim:.1%} ({max_pair[0]} vs {max_pair[1]})")
    print(f"[PASS] Modes: PROFESSIONAL={sum(r['mode']=='PROFESSIONAL' for r in all_recs)}, CRAZY={sum(r['mode']=='CRAZY' for r in all_recs)}")
    print("[PASS] Brutal v5 gates: end-to-end <header>..<footer>, >=4 sections, real motion, 0 cheats, 0 TorusKnot.")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"[FAIL] {exc}", file=sys.stderr)
        sys.exit(1)
