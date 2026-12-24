#!/usr/bin/env python3
"""100% Real-Website Dataset Builder (ZERO handwritten templates or synthetic palettes).

Reads reference websites from `urls.json` (plus any `.har` captures inside `captures/`
from `reverse-api-engineer` or Chrome DevTools), fetches each site's REAL HTML and
linked CSS stylesheets, strips tracking/minified bloat, extracts real design tokens
(CSS variables, colors, fonts, @keyframes, animation libraries, semantic DOM structure),
and writes domain-disjoint `data/train.jsonl` and `data/val.jsonl`.
"""

import json
import re
import ssl
import urllib.parse
import urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

SYSTEM_PROMPT = (
    "You are a Web Design & Motion Architect trained strictly on real reference websites across TWO modes:\n"
    "- **[MODE: PROFESSIONAL]**: Product & company websites. Clean semantic structure, eye-catching non-generic "
    "color palette, and restrained motion (maximum 2-3 subtle animations; looks strong without scroll effects).\n"
    "- **[MODE: CRAZY]**: 3D / WebGL / GSAP ScrollTrigger / Lenis flagship experiences with bold color palettes, "
    "cinematic transitions, and scroll choreography.\n"
    "Output structured Design DNA (real hex palette, CSS custom properties, typography, @keyframes/motion stack) "
    "and clean semantic markup & styles derived from real web craft—never generic slop or placeholders."
)

HEX_RE = re.compile(r"#(?:[0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b")
CSS_VAR_RE = re.compile(r"(--[a-zA-Z0-9_-]{2,40})\s*:\s*([^;}{]{1,70});")
KEYFRAME_RE = re.compile(r"@keyframes\s+[a-zA-Z0-9_-]+\s*\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}", re.S)
FONT_FAM_RE = re.compile(r"font-family\s*:\s*([^;}{]{2,80});", re.I)
LINK_CSS_RE = re.compile(r'<link[^>]+rel=["\']stylesheet["\'][^>]+href=["\']([^"\']+)["\']', re.I)
LINK_CSS_RE2 = re.compile(r'<link[^>]+href=["\']([^"\']+)["\'][^>]+rel=["\']stylesheet["\']', re.I)
STYLE_BLOCK_RE = re.compile(r"<style[^>]*>(.*?)</style>", re.I | re.S)
TITLE_RE = re.compile(r"<title[^>]*>(.*?)</title>", re.I | re.S)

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


def http_get(url: str, max_bytes: int = 350_000) -> str:
    ctx = ssl.create_default_context()
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/126.0 Safari/537.36",
            "Accept": "text/html,text/css,application/xhtml+xml,*/*",
        },
    )
    with urllib.request.urlopen(req, timeout=12, context=ctx) as resp:
        return resp.read(max_bytes).decode("utf-8", errors="ignore")


def clean_dom_excerpt(html: str, limit: int = 3200) -> str:
    body_m = re.search(r"<body[^>]*>(.*?)</body>", html, re.I | re.S)
    chunk = body_m.group(1) if body_m else html
    # Strip scripts, styles, comments, and oversized inline SVGs/data URIs
    chunk = re.sub(r"<script\b[^>]*>.*?</script>", "", chunk, flags=re.I | re.S)
    chunk = re.sub(r"<style\b[^>]*>.*?</style>", "", chunk, flags=re.I | re.S)
    chunk = re.sub(r"<!--.*?-->", "", chunk, flags=re.S)
    chunk = re.sub(r"<svg\b[^>]*>.*?</svg>", "<svg><!-- vector --></svg>", chunk, flags=re.I | re.S)
    chunk = re.sub(r"data:image/[^\"'\s)]+", "data:image/omitted", chunk, flags=re.I)
    chunk = re.sub(r"\s+", " ", chunk).strip()
    return chunk[:limit]


def scrape_real_site(entry: dict) -> dict | None:
    url = entry["url"]
    slug = entry["slug"]
    mode = entry["mode"]
    focus = entry["focus"]
    try:
        html = http_get(url, max_bytes=400_000)
    except Exception as exc:
        print(f"[SKIP] {slug} ({url}): {exc}")
        return None

    # Fetch up to 3 linked external stylesheets from the real site
    css_hrefs = list(dict.fromkeys(LINK_CSS_RE.findall(html) + LINK_CSS_RE2.findall(html)))
    css_blobs = STYLE_BLOCK_RE.findall(html)
    for href in css_hrefs[:3]:
        full_css_url = urllib.parse.urljoin(url, href)
        try:
            css_blobs.append(http_get(full_css_url, max_bytes=200_000))
        except Exception:
            pass

    all_css = "\n".join(css_blobs)
    combined = html + "\n" + all_css

    title = ""
    if m := TITLE_RE.search(html):
        title = re.sub(r"\s+", " ", m.group(1)).strip()[:120]

    # Real colors from the site's actual CSS & HTML
    hexes = [h.lower() for h in HEX_RE.findall(combined)]
    top_colors = [c for c, _ in Counter(hexes).most_common(14)]

    # Real CSS custom properties from the site's actual CSS
    css_vars = {}
    for k, v in CSS_VAR_RE.findall(all_css):
        if len(css_vars) >= 24:
            break
        if any(tok in k.lower() for tok in ("color", "bg", "surface", "text", "ink", "accent", "font", "primary", "secondary", "brand", "ease", "duration", "radius")):
            css_vars[k] = v.strip()

    # Real fonts & @keyframes from the site's actual CSS
    fonts = list(dict.fromkeys(f.strip().strip("'\"") for f in FONT_FAM_RE.findall(all_css)))[:8]
    keyframes = [re.sub(r"\s+", " ", kf).strip()[:450] for kf in KEYFRAME_RE.findall(all_css)[:4]]
    libs = [name for name, pat in LIB_PATTERNS.items() if pat.search(combined)]
    dom_excerpt = clean_dom_excerpt(html, limit=3000)

    return {
        "slug": slug,
        "url": url,
        "domain": urllib.parse.urlparse(url).netloc,
        "mode": mode,
        "focus": focus,
        "title": title,
        "colors": top_colors,
        "css_vars": css_vars,
        "fonts": fonts,
        "libraries": libs,
        "keyframes": keyframes,
        "dom_excerpt": dom_excerpt,
    }


def ingest_har_captures(captures_dir: Path) -> list[dict]:
    records = []
    for har_path in sorted(captures_dir.glob("*.har")):
        try:
            har = json.loads(har_path.read_text(encoding="utf-8", errors="ignore"))
        except Exception:
            continue
        entries = har.get("log", {}).get("entries", [])
        html_blob, css_blobs, api_urls = "", [], []
        first_url = f"har://{har_path.stem}"
        for e in entries:
            u = e.get("request", {}).get("url", "")
            mime = e.get("response", {}).get("content", {}).get("mimeType", "")
            txt = e.get("response", {}).get("content", {}).get("text", "") or ""
            if "text/html" in mime and not html_blob and txt:
                html_blob = txt[:400_000]
                first_url = u
            elif "text/css" in mime and txt:
                css_blobs.append(txt[:200_000])
            elif "json" in mime or "/api/" in u:
                api_urls.append(u.split("?")[0])
        all_css = "\n".join(css_blobs)
        combined = html_blob + "\n" + all_css
        if not combined.strip():
            continue
        records.append({
            "slug": f"har_{har_path.stem}",
            "url": first_url,
            "domain": urllib.parse.urlparse(first_url).netloc or har_path.stem,
            "mode": "CRAZY" if any(k in combined.lower() for k in ("three", "webgl", "scrolltrigger")) else "PROFESSIONAL",
            "focus": f"HAR reverse-api capture ({len(set(api_urls))} endpoints)",
            "title": har_path.stem,
            "colors": [c for c, _ in Counter(h.lower() for h in HEX_RE.findall(combined)).most_common(14)],
            "css_vars": {k: v.strip() for k, v in CSS_VAR_RE.findall(all_css)[:24]},
            "fonts": list(dict.fromkeys(f.strip().strip("'\"") for f in FONT_FAM_RE.findall(all_css)))[:8],
            "libraries": [n for n, pat in LIB_PATTERNS.items() if pat.search(combined)],
            "keyframes": [re.sub(r"\s+", " ", kf).strip()[:450] for kf in KEYFRAME_RE.findall(all_css)[:4]],
            "dom_excerpt": clean_dom_excerpt(html_blob, limit=3000),
        })
    return records


def format_training_record(site: dict) -> dict:
    mode = site["mode"]
    prompt = (
        f"[MODE: {mode}] Analyze and design a web architecture inspired by real reference site "
        f"{site['url']} ({site['title'] or site['slug']}). Focus on: {site['focus']}. "
        f"Extract its exact color system, typography, CSS tokens, motion stack, and semantic layout."
    )

    css_var_lines = "\n".join(f"  {k}: {v};" for k, v in site["css_vars"].items()) or "  /* Derived directly from site hex tokens */"
    kf_block = "\n".join(site["keyframes"]) if site["keyframes"] else "/* Motion driven via JS library stack */"

    response = (
        f"<!-- SOURCE: url={site['url']} domain={site['domain']} mode={mode} -->\n"
        f"### Reference Design DNA — {site['title'] or site['slug']}\n"
        f"- **Mode:** `{mode}`\n"
        f"- **Reference URL:** {site['url']}\n"
        f"- **Extracted Real Palette:** {', '.join(site['colors']) if site['colors'] else 'WebGL/Canvas-driven dynamic palette'}\n"
        f"- **Extracted Fonts:** {', '.join(site['fonts']) if site['fonts'] else 'System / WebGL typography'}\n"
        f"- **Detected Motion & 3D Stack:** {', '.join(site['libraries']) if site['libraries'] else 'Native CSS transitions / custom JS'}\n\n"
        f"### Extracted CSS Tokens & Motion Rules\n"
        f"```css\n:root {{\n{css_var_lines}\n}}\n\n{kf_block}\n```\n\n"
        f"### Cleaned Real DOM Structure Excerpt\n"
        f"```html\n{site['dom_excerpt']}\n```"
    )

    return {
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
            {"role": "assistant", "content": response},
        ]
    }


def main() -> None:
    root = Path(__file__).resolve().parent
    urls = json.loads((root / "urls.json").read_text(encoding="utf-8"))
    data_dir = root / "data"
    captures_dir = root / "captures"
    data_dir.mkdir(exist_ok=True)
    captures_dir.mkdir(exist_ok=True)

    scraped = []
    with ThreadPoolExecutor(max_workers=6) as pool:
        futs = {pool.submit(scrape_real_site, e): e["slug"] for e in urls}
        for fut in as_completed(futs):
            res = fut.result()
            if res:
                scraped.append(res)
                print(f"[OK] {res['slug']:15s} | mode={res['mode']:12s} | colors={len(res['colors']):2d} | vars={len(res['css_vars']):2d} | libs={res['libraries']}")

    # Preserve urls.json ordering + append any local reverse-api HAR captures
    order = {e["slug"]: i for i, e in enumerate(urls)}
    scraped.sort(key=lambda r: order.get(r["slug"], 999))
    scraped.extend(ingest_har_captures(captures_dir))

    # Save raw extracted real-site JSON for inspection
    (data_dir / "site_dna.json").write_text(json.dumps(scraped, indent=2, ensure_ascii=False), encoding="utf-8")

    # Strict domain-disjoint split: hold out 1 PROFESSIONAL + 2 CRAZY sites for val.jsonl
    val_slugs = {"loopsii", "nabilissa", "yugaantar"}
    train_sites = [s for s in scraped if s["slug"] not in val_slugs]
    val_sites = [s for s in scraped if s["slug"] in val_slugs]

    with (data_dir / "train.jsonl").open("w", encoding="utf-8") as f:
        for s in train_sites:
            f.write(json.dumps(format_training_record(s), ensure_ascii=False) + "\n")

    with (data_dir / "val.jsonl").open("w", encoding="utf-8") as f:
        for s in val_sites:
            f.write(json.dumps(format_training_record(s), ensure_ascii=False) + "\n")

    print(f"\nBuilt 100% real-website dataset (ZERO synthetic templates):")
    print(f"  -> data/train.jsonl ({len(train_sites)} unique websites)")
    print(f"  -> data/val.jsonl   ({len(val_sites)} unique held-out websites)")


if __name__ == "__main__":
    main()
