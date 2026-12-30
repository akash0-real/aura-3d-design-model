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
    ("inspired by http", "Meta-training leakage in UI copy (mentions reference URL)"),
    ("extracted directly from", "Meta-training leakage in UI copy"),
    ("palette tokens", "Meta-training leakage in UI copy"),
    ("semantic css variables", "Meta-training leakage in UI copy"),
    ("zero generic placeholders", "Meta-training leakage in UI copy"),
    ("zero bento boxes", "Meta-training leakage in UI copy"),
    ("high-contrast a11y", "Meta-training leakage in UI copy"),
    ("gsap.ticker.set(", "Hallucinated GSAP API (`gsap.ticker.set` does not exist)"),
    (".addEventListener('wheel'", "Broken Lenis/wheel listener pattern"),
]

ALLOWED_SCRIPT_CDN_HOSTS = (
    "cdn.jsdelivr.net",
    "unpkg.com",
    "cdnjs.cloudflare.com",
    "esm.sh",
    "cdn.skypack.dev",
)


def _hex_to_rgb(h: str) -> tuple[int, int, int] | None:
    h = h.strip().lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    if len(h) != 6:
        return None
    try:
        return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    except ValueError:
        return None


def _rel_lum(rgb: tuple[int, int, int]) -> float:
    def ch(v: int) -> float:
        s = v / 255.0
        return s / 12.92 if s <= 0.03928 else ((s + 0.055) / 1.055) ** 2.4
    return 0.2126 * ch(rgb[0]) + 0.7152 * ch(rgb[1]) + 0.0722 * ch(rgb[2])


def _contrast_ratio(c1: tuple[int, int, int], c2: tuple[int, int, int]) -> float:
    l1, l2 = _rel_lum(c1), _rel_lum(c2)
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)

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

    # Check duplicate element IDs (e.g. copy-pasted <section id="cards"> twice)
    ids = re.findall(r'\bid\s*=\s*["\']([^"\']+)["\']', html_no_script, re.I)
    seen_ids: set[str] = set()
    dup_ids: set[str] = set()
    for _id in ids:
        if _id in seen_ids:
            dup_ids.add(_id)
        seen_ids.add(_id)
    if dup_ids:
        errors.append(f"Duplicate HTML id attribute(s): {', '.join(sorted(dup_ids)[:3])}")

    # Check external script URLs are real CDNs (ban hallucinated brand URLs)
    for src in re.findall(r'<script[^>]+src\s*=\s*["\'](https?://[^"\']+)["\']', html, re.I):
        if not any(host in src.lower() for host in ALLOWED_SCRIPT_CDN_HOSTS):
            errors.append(f"Fake/untrusted external script URL `{src}` (use only real CDN scripts)")
        if "three.module.js" in src.lower():
            errors.append("Invalid `<script src=\"...three.module.js\">` — ES modules MUST be loaded via `<script type=\"importmap\">` + `<script type=\"module\"> import * as THREE from 'three'`")

    # Three.js / ES module runtime checks (trigger whenever THREE. OR import from 'three' appears)
    has_three_import = bool(re.search(r"import\s+[^;]+\s+from\s+['\"]three['\"]", html))
    uses_three = has_three_import or ("THREE." in html) or ("three.module.js" in html)
    if uses_three:
        if not has_three_import or not re.search(r'<script[^>]+type\s*=\s*["\']module["\']', html, re.I):
            errors.append("Uses `THREE.` without `<script type=\"module\">` and `import * as THREE from 'three'` (causes ReferenceError: THREE is not defined)")
        for req in ("WebGLRenderer", "requestAnimationFrame"):
            if req not in html:
                errors.append(f"Uses Three.js but missing `{req}`")
        if ".render(" not in html:
            errors.append("Uses Three.js but missing `renderer.render(...)` call")
        if ("MeshStandardMaterial" in html or "MeshPhysicalMaterial" in html) and "Light(" not in html:
            errors.append("Uses PBR material without any Three.js Light")
        if not re.search(r'"three"\s*:\s*"https://[^"]+"', html):
            errors.append('Broken Three.js importmap: `"three"` MUST map to a real `"https://..."` module URL')

    # Hallucinated / broken runtime JS APIs
    if re.search(r"\b\w*len\w*\.init\s*\(", html, re.I) or "lenis.init(" in html.lower():
        errors.append("Hallucinated Lenis API: `lenis.init()` does not exist (causes TypeError)")
    if "ScrollTrigger" in html and not re.search(r"ScrollTrigger(?:\.min)?\.js", html, re.I):
        errors.append("Uses `ScrollTrigger` without loading `ScrollTrigger.min.js` CDN script")
    if re.search(r"gsap\.to\([^)]*opacity\s*:\s*0\b", html) and "scrollTrigger" not in html:
        errors.append("`gsap.to(..., { opacity: 0 })` hides content permanently (use `gsap.from(..., { opacity: 0 })` instead)")

    # Layout killers & invalid CSS
    css_blocks_raw = "\n".join(re.findall(r"<style[^>]*>(.*?)</style>", html, re.S | re.I))
    if css_blocks_raw.count("{") != css_blocks_raw.count("}"):
        errors.append(f"Unbalanced CSS braces (`{{`={css_blocks_raw.count('{')} vs `}}`={css_blocks_raw.count('}')})")
    if len(html) < 5800:
        errors.append(f"Too shallow / 1-scroll toy page ({len(html)} chars < 5800 minimum for a full multi-section website)")
    m_main_cls = re.search(r'<main[^>]+class\s*=\s*["\']([^"\']+)["\']', html_no_script, re.I)
    if m_main_cls:
        for cls in m_main_cls.group(1).split():
            if re.search(rf"\.{re.escape(cls)}\s*\{{[^}}]*grid-template-columns\s*:\s*repeat\(\s*(?:12|16)\b", css_blocks_raw, re.I):
                errors.append(f"Layout collapse bug: `<main class=\"{cls}\">` puts all sections into a multi-column horizontal grid instead of stacking full-width vertical bands")
    if re.search(r"justify-content\s*:[^;]+;\s*space-between\s*;", html, re.I):
        errors.append("Invalid CSS syntax (`space-between;` missing property name)")
    if re.search(r"\b(?:main|footer)\s*\{[^}]*position\s*:\s*fixed\b", html, re.I):
        errors.append("Layout bug: `<main>` or `<footer>` uses `position: fixed`, covering scrollable page content")
    if re.search(r"body\s*\{[^}]*display\s*:\s*flex\b[^}]*align-items\s*:\s*center\b", html, re.I):
        errors.append("Layout bug: `body { display: flex; align-items: center }` breaks vertical multi-section page flow")
    if re.search(r"body\s*\{[^}]*color\s*:\s*var\(--[^)]*(?:surf|sf|bg)[^)]*\)", html, re.I):
        errors.append("Contrast bug: `body` text `color` uses a surface/background CSS variable instead of `--*-ink`")

    # Programmatic WCAG contrast check for body / surface / card / tile text containers
    css_blocks = "\n".join(re.findall(r"<style[^>]*>(.*?)</style>", html, re.S | re.I))
    var_hex: dict[str, tuple[int, int, int]] = {}
    for vname, vhex in re.findall(r"(--[a-zA-Z0-9_-]+)\s*:\s*(#[0-9a-fA-F]{3,6})\b", css_blocks):
        rgb = _hex_to_rgb(vhex)
        if rgb:
            var_hex[vname] = rgb
    for sel, rule_body in re.findall(r"([^{}@]+)\{([^{}]+)\}", css_blocks):
        sel_l = sel.strip().lower()
        if not any(tok in sel_l for tok in ("body", "section", ".card", ".tile")):
            continue
        m_bg = re.search(r"\bbackground(?:-color)?\s*:\s*var\((--[a-zA-Z0-9_-]+)\)", rule_body)
        m_fg = re.search(r"(?<![a-zA-Z-])color\s*:\s*var\((--[a-zA-Z0-9_-]+)\)", rule_body)
        if m_bg and m_fg and m_bg.group(1) in var_hex and m_fg.group(1) in var_hex:
            # Skip accent CTA banners; focus on unreadable low-contrast text (< 2.5:1)
            cr = _contrast_ratio(var_hex[m_bg.group(1)], var_hex[m_fg.group(1)])
            if cr < 2.5:
                errors.append(
                    f"Contrast bug in `{sel.strip()}`: `color: var({m_fg.group(1)})` on `background: var({m_bg.group(1)})` has ratio {cr:.2f}:1 (< 2.5:1)"
                )
                break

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
