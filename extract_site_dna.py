#!/usr/bin/env python3
"""Lightweight Design DNA extractor for reference websites.
Fetches public HTML/CSS headers (non-intrusively, standard HTTP GET) and extracts:
- Page title & meta description
- Theme color & inline CSS custom properties / hex colors
- Detected web fonts (Google Fonts, Typekit, @font-face)
- Detected motion / 3D libraries (GSAP, Three.js, Lenis, WebGL, Pixi, Lottie, Framer, Barba, Webflow)
"""

import json
import re
import ssl
import urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

URLS = [
    ("beachhack", "https://www.beachhack.in/", "cool theme & design"),
    ("vivmgmt", "https://vivmgmt.com/", "cool transitions"),
    ("neutomni", "https://neutomni.com/", "cool scrolling animations"),
    ("nabilissa", "https://nabilissa.com/", "cool cinematography & storytelling"),
    ("charlesleclerc", "https://charlesleclerc.com/en/", "really good layout & visual style"),
    ("landonorris", "https://landonorris.com/", "crazy 3D hero & animations"),
    ("yugaantar", "https://yugaantar.org/", "nice theme & atmosphere"),
    ("loopsii", "https://loopsii.com/", "modern layouts"),
    ("igloo", "https://www.igloo.inc/", "3D WebGL interactions"),
    ("kprverse", "https://kprverse.com/", "crazy story animations"),
    ("manayerbamate", "https://en.manayerbamate.com/", "crazy color palette & animations"),
    ("ecell_rvu", "https://ecell-rvu.vercel.app/", "summit/platform theme & layout"),
]

HEX_RE = re.compile(r"#(?:[0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b")
CSS_VAR_RE = re.compile(r"(--[a-zA-Z0-9_-]+)\s*:\s*([^;}{]{1,60});")
GFONT_RE = re.compile(r"fonts\.googleapis\.com/css2?\?[^\"'\s>]+")
TITLE_RE = re.compile(r"<title[^>]*>(.*?)</title>", re.I | re.S)
META_DESC_RE = re.compile(r'<meta[^>]+name=["\']description["\'][^>]+content=["\']([^"\']+)["\']', re.I)
THEME_COLOR_RE = re.compile(r'<meta[^>]+name=["\']theme-color["\'][^>]+content=["\']([^"\']+)["\']', re.I)

LIB_PATTERNS = {
    "gsap": re.compile(r"gsap|scrolltrigger|greensock", re.I),
    "threejs": re.compile(r"three\.js|three\.module|webgl|shader|glsl", re.I),
    "lenis": re.compile(r"lenis|locomotive-scroll", re.I),
    "barba": re.compile(r"barba\.js|data-barba", re.I),
    "lottie": re.compile(r"lottie|bodymovin", re.I),
    "framer": re.compile(r"framer-motion|framer", re.I),
    "webflow": re.compile(r"webflow", re.I),
    "nextjs": re.compile(r"__next|_next/static", re.I),
}


def inspect_url(slug: str, url: str, user_note: str) -> dict:
    ctx = ssl.create_default_context()
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/126.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml",
        },
    )
    result = {
        "slug": slug,
        "url": url,
        "user_note": user_note,
        "status": "ok",
        "title": "",
        "description": "",
        "theme_color": "",
        "top_hex_colors": [],
        "css_vars_sample": {},
        "google_fonts": [],
        "libraries": [],
    }
    try:
        with urllib.request.urlopen(req, timeout=12, context=ctx) as resp:
            html = resp.read(350_000).decode("utf-8", errors="ignore")
    except Exception as exc:
        result["status"] = f"fetch_error: {type(exc).__name__}: {exc}"
        return result

    if m := TITLE_RE.search(html):
        result["title"] = re.sub(r"\s+", " ", m.group(1)).strip()[:120]
    if m := META_DESC_RE.search(html):
        result["description"] = re.sub(r"\s+", " ", m.group(1)).strip()[:220]
    if m := THEME_COLOR_RE.search(html):
        result["theme_color"] = m.group(1).strip()

    hexes = [h.lower() for h in HEX_RE.findall(html)]
    result["top_hex_colors"] = [c for c, _ in Counter(hexes).most_common(12)]

    vars_found = {}
    for k, v in CSS_VAR_RE.findall(html):
        if len(vars_found) < 16 and any(t in k.lower() for t in ("bg", "color", "accent", "font", "surface", "text", "primary", "secondary")):
            vars_found[k] = v.strip()
    result["css_vars_sample"] = vars_found

    result["google_fonts"] = list(dict.fromkeys(GFONT_RE.findall(html)))[:4]
    result["libraries"] = [name for name, pat in LIB_PATTERNS.items() if pat.search(html)]
    return result


def main() -> None:
    out_path = Path(__file__).resolve().parent / "data" / "site_dna.json"
    out_path.parent.mkdir(exist_ok=True)
    results = []
    with ThreadPoolExecutor(max_workers=6) as pool:
        futs = {pool.submit(inspect_url, s, u, n): s for s, u, n in URLS}
        for fut in as_completed(futs):
            res = fut.result()
            results.append(res)
            print(
                f"[{res['slug']:15s}] {res['status'][:24]:24s} | libs={res['libraries']} | colors={res['top_hex_colors'][:5]}"
            )

    results.sort(key=lambda r: [s for s, _, _ in URLS].index(r["slug"]))
    out_path.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nSaved extracted Design DNA -> {out_path}")


if __name__ == "__main__":
    main()
