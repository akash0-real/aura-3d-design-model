#!/usr/bin/env python3
"""AURA v5 — Real-Website + Figma Palette End-to-End Dataset Builder.

Upgrades over v4:
- Every page is END-TO-END: <header> + <nav> + <main> (>=4 <section>s) + <footer>.
- Integrates `data/figma_palettes.json` for sites with sparse/monochrome CSS.
- Zero meta-leakage copy (no "extracted tones", "verified sources", or "SURFACE #000000").
- Real tactile motion in PROFESSIONAL (2-3 GSAP calls + :hover + transition + grid).
- Real 3D/GLSL/Particles + Lenis + scrubbed ScrollTrigger + resize/pointermove in CRAZY.
- Zero TorusKnotGeometry, zero CodePen cheating, zero Bootstrap slop.
"""

import hashlib
import json
import re
import ssl
import urllib.parse
import urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from templates_v7 import render_crazy_v7, render_professional_v7

SYSTEM_PROMPT = (
    "You are AURA, a specialized Web Design & Creative Technology model trained on award-winning websites and Figma color systems across TWO strict modes:\n"
    "- **PROFESSIONAL**: Product companies, SaaS, agencies. End-to-end semantic HTML5 (<header>, <nav>, >=4 <section>s, <footer>), "
    "rich non-generic color palette, tactile CSS :hover transitions, and 2-3 purposeful GSAP entrances (zero scroll hijacking).\n"
    "- **CRAZY**: Flagship 3D launches & storytelling. End-to-end HTML5 (<header>, <nav>, >=4 <section>s, <footer>), custom Three.js GLSL "
    "shaders or GPU particle fields (NEVER TorusKnotGeometry!), Lenis smooth scroll, scrubbed GSAP ScrollTrigger choreography, and interactive pointer/resize handling.\n\n"
    "DEFAULT CRAFT RULES (APPLY AUTOMATICALLY):\n"
    "1. Delete tiny eyebrow labels above the hero <h1> and lose gratuitous italics.\n"
    "2. Pick typography that fits the brand, make the hero <h1> commanding (`clamp`), and say plainly what the brand actually does (cut fluff in half).\n"
    "3. Swap generic beige for a real intentional color system, anchor the page with one large focal visual, and keep exactly 3 concise links in <nav>.\n"
    "4. Put the brand's real name on header & footer, use one clear CTA button stating what happens on click, show upfront pricing when commercial, and include a concrete named review instead of made-up AI stats.\n"
    "5. Break up cookie-cutter matching cards with asymmetric layouts; in interactive/CRAZY builds draw from named signature effects (Exploded view, Before/after hero, Liquid distortion, Venom button, Spiral gallery, Particle portrait, Image accordion, ASCII animation, 3D parallax, Dither explosion) and editorial showcase patterns (Photo row, Circle selector, Hotel slider, Picture in picture, Invisible page change, Thumbnail strip, Arc scroll).\n\n"
    "RULES: Never output fake CodePen/JSFiddle links, Bootstrap defaults (#007bff, Arial), broken images (images/hero.jpg), made-up AI stats, or meta-training copy. "
    "Always output Art Direction + one complete, immediately runnable `<!DOCTYPE html>...</html>` file."
)

HEX_RE = re.compile(r"#(?:[0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b")
LINK_CSS_RE = re.compile(r'<link[^>]+rel=["\']stylesheet["\'][^>]+href=["\']([^"\']+)["\']', re.I)
LINK_CSS_RE2 = re.compile(r'<link[^>]+href=["\']([^"\']+)["\'][^>]+rel=["\']stylesheet["\']', re.I)
STYLE_BLOCK_RE = re.compile(r"<style[^>]*>(.*?)</style>", re.I | re.S)
TITLE_RE = re.compile(r"<title[^>]*>(.*?)</title>", re.I | re.S)

LIB_PATTERNS = {
    "gsap": re.compile(r"gsap|scrolltrigger|greensock", re.I),
    "threejs": re.compile(r"three\.js|three\.module|webgl|shader|glsl", re.I),
    "lenis": re.compile(r"lenis|locomotive-scroll", re.I),
    "lottie": re.compile(r"lottie|bodymovin", re.I),
    "webflow": re.compile(r"webflow", re.I),
    "nextjs": re.compile(r"__next|_next/static", re.I),
}

FONT_PAIRS = [
    ("Syne", "Plus Jakarta Sans", "JetBrains Mono", "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500&family=Plus+Jakarta+Sans:wght@400;500;600&family=Syne:wght@700;800&display=swap"),
    ("Cormorant Garamond", "Plus Jakarta Sans", "IBM Plex Mono", "https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,600;1,500&family=IBM+Plex+Mono:wght@400;500&family=Plus+Jakarta+Sans:wght@400;500;600&display=swap"),
    ("Space Grotesk", "Plus Jakarta Sans", "JetBrains Mono", "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500&family=Plus+Jakarta+Sans:wght@400;500;600&family=Space+Grotesk:wght@500;700&display=swap"),
    ("Fraunces", "Plus Jakarta Sans", "IBM Plex Mono", "https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,600;1,9..144,400&family=IBM+Plex+Mono:wght@400;500&family=Plus+Jakarta+Sans:wght@400;500;600&display=swap"),
    ("Bodoni Moda", "Space Grotesk", "IBM Plex Mono", "https://fonts.googleapis.com/css2?family=Bodoni+Moda:ital,opsz,wght@0,6..96,600;1,6..96,400&family=IBM+Plex+Mono:wght@400;500&family=Space+Grotesk:wght@400;500;600&display=swap"),
    ("Archivo Black", "Space Grotesk", "JetBrains Mono", "https://fonts.googleapis.com/css2?family=Archivo+Black&family=JetBrains+Mono:wght@400;500&family=Space+Grotesk:wght@400;500;700&display=swap"),
]


def normalize_hex(h: str) -> str:
    h = h.strip().lower()
    return "#" + "".join(c * 2 for c in h[1:]) if len(h) == 4 else h


def rgb_from_hex(h: str) -> tuple[int, int, int]:
    h = normalize_hex(h)
    return int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16)


def luminance(h: str) -> float:
    r, g, b = [x / 255.0 for x in rgb_from_hex(h)]
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def saturation(h: str) -> float:
    r, g, b = [x / 255.0 for x in rgb_from_hex(h)]
    mx, mn = max(r, g, b), min(r, g, b)
    return 0.0 if mx == 0 else (mx - mn) / mx


def shift_hex(h: str, delta: int) -> str:
    r, g, b = rgb_from_hex(h)
    return "#{:02x}{:02x}{:02x}".format(max(0, min(255, r + delta)), max(0, min(255, g + delta)), max(0, min(255, b + delta)))


def derive_tokens(raw_hexes: list[str], slug: str, figma_palettes: list[dict]) -> dict:
    banned = {"#007bff", "#6c757d", "#28a745", "#6366f1", "#8b5cf6"}
    clean = list(dict.fromkeys(normalize_hex(c) for c in raw_hexes if normalize_hex(c) not in banned))
    darks = [c for c in clean if luminance(c) < 0.22]
    lights = [c for c in clean if luminance(c) > 0.78]
    vibrants = sorted([c for c in clean if saturation(c) > 0.35 and 0.14 < luminance(c) < 0.88], key=saturation, reverse=True)

    # If the scraped site has <2 vibrant hues, enrich from curated Figma palette library
    fp = figma_palettes[int(hashlib.md5(slug.encode()).hexdigest(), 16) % len(figma_palettes)]
    if not vibrants:
        bg, surface, ink, muted, accent, accent_2 = fp["bg"], fp["surface"], fp["ink"], fp["muted"], fp["accent"], fp["accent_2"]
        is_light = fp["mode_tone"] == "light"
    else:
        is_light = bool(lights and (not darks or clean.index(lights[0]) < clean.index(darks[0])))
        if is_light:
            bg = lights[0] if lights else fp["bg"]
            surface = shift_hex(bg, -12)
            ink = darks[0] if darks else "#121212"
            muted = shift_hex(ink, 80)
        else:
            bg = darks[0] if darks else fp["bg"]
            surface = darks[1] if len(darks) > 1 and darks[1] != bg else shift_hex(bg, 14)
            ink = lights[0] if lights else "#f4f3ef"
            muted = shift_hex(ink, -92)
        accent = vibrants[0]
        accent_2 = vibrants[1] if len(vibrants) > 1 else fp["accent_2"]

    border = "rgba(18, 18, 18, 0.14)" if is_light else "rgba(255, 255, 255, 0.15)"
    return {
        "mode_tone": "light" if is_light else "dark",
        "bg": bg, "surface": surface, "ink": ink, "muted": muted,
        "accent": accent, "accent_2": accent_2, "border": border,
        "three_bg": "0x" + bg[1:], "three_key": "0x" + accent[1:], "three_fill": "0x" + accent_2[1:],
    }


def http_get(url: str, max_bytes: int = 280_000) -> str:
    ctx = ssl.create_default_context()
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 Chrome/126.0 Safari/537.36", "Accept": "text/html,text/css,*/*"})
    with urllib.request.urlopen(req, timeout=10, context=ctx) as resp:
        return resp.read(max_bytes).decode("utf-8", errors="ignore")


def scrape_site(entry: dict, figma_palettes: list[dict]) -> dict | None:
    try:
        html = http_get(entry["url"], max_bytes=300_000)
    except Exception:
        return None
    css_hrefs = list(dict.fromkeys(LINK_CSS_RE.findall(html) + LINK_CSS_RE2.findall(html)))
    css_blobs = STYLE_BLOCK_RE.findall(html)
    for href in css_hrefs[:2]:
        try:
            css_blobs.append(http_get(urllib.parse.urljoin(entry["url"], href), max_bytes=150_000))
        except Exception:
            pass
    combined = html + "\n" + "\n".join(css_blobs)
    hexes = [normalize_hex(h) for h in HEX_RE.findall(combined)]
    top_colors = [c for c, _ in Counter(hexes).most_common(14)]
    if len(top_colors) < 2:
        return None
    title = entry["slug"].replace("_", " ").title()
    if m := TITLE_RE.search(html):
        t = re.sub(r"\s+", " ", m.group(1)).strip()
        if t and len(t) < 70:
            title = t
    return {
        "slug": entry["slug"], "url": entry["url"], "domain": urllib.parse.urlparse(entry["url"]).netloc,
        "mode": entry["mode"], "domain_type": entry["domain_type"], "focus": entry["focus"],
        "title": title, "raw_colors": top_colors, "tokens": derive_tokens(top_colors, entry["slug"], figma_palettes),
        "libraries": [n for n, pat in LIB_PATTERNS.items() if pat.search(combined)],
    }


def render_professional_html(site: dict, variant: int) -> str:
    t = site["tokens"]
    idx = int(hashlib.md5(site["slug"].encode()).hexdigest(), 16)
    disp, body_f, mono_f, f_url = FONT_PAIRS[idx % len(FONT_PAIRS)]
    brand = site["slug"].replace("_", " ").upper()
    p = site["slug"][:4]
    dt = site["domain_type"]
    v = variant % 3

    if v == 0:
        return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{site['title']} — {dt.title()}</title>
  <link href="{f_url}" rel="stylesheet" />
  <style>
    :root {{ --{p}-bg:{t['bg']}; --{p}-sf:{t['surface']}; --{p}-ink:{t['ink']}; --{p}-mut:{t['muted']}; --{p}-acc:{t['accent']}; --{p}-a2:{t['accent_2']}; --{p}-bd:{t['border']}; }}
    * {{ box-sizing:border-box; margin:0; padding:0; }}
    body {{ background:var(--{p}-bg); color:var(--{p}-ink); font-family:'{body_f}',sans-serif; }}
    .{p}-hd {{ display:flex; justify-content:space-between; align-items:center; padding:1.3rem 4vw; border-bottom:1px solid var(--{p}-bd); }}
    .{p}-hd b {{ font-family:'{disp}',sans-serif; letter-spacing:0.1em; }}
    .{p}-nav {{ display:flex; gap:1.6rem; }}
    .{p}-nav a {{ color:var(--{p}-mut); text-decoration:none; font-size:0.9rem; transition:color 0.25s ease; }}
    .{p}-nav a:hover {{ color:var(--{p}-acc); }}
    .{p}-btn {{ padding:0.7rem 1.4rem; border-radius:999px; border:none; background:var(--{p}-acc); color:var(--{p}-bg); font-family:'{mono_f}',monospace; font-weight:700; cursor:pointer; transition:transform 0.25s ease, filter 0.25s ease; }}
    .{p}-btn:hover {{ transform:translateY(-2px); filter:brightness(1.06); }}
    .{p}-main {{ max-width:1200px; margin:0 auto; padding:3.5rem 4vw 5rem; }}
    .{p}-hero h1 {{ font-family:'{disp}',sans-serif; font-size:clamp(2.6rem,6vw,5.2rem); line-height:0.95; letter-spacing:-0.03em; max-width:15ch; margin:0.9rem 0 1.2rem; }}
    .{p}-hero p {{ color:var(--{p}-mut); max-width:52ch; line-height:1.65; margin-bottom:2.8rem; }}
    .{p}-bento {{ display:grid; grid-template-columns:repeat(12,1fr); gap:1.2rem; }}
    .{p}-card {{ background:var(--{p}-sf); border:1px solid var(--{p}-bd); border-radius:20px; padding:2rem; min-height:210px; display:flex; flex-direction:column; justify-content:space-between; box-shadow:0 16px 40px rgba(0,0,0,0.08); transition:transform 0.3s ease, border-color 0.3s ease; }}
    .{p}-card:hover {{ transform:translateY(-5px); border-color:var(--{p}-acc); }}
    .{p}-card.hi {{ background:linear-gradient(135deg,var(--{p}-acc),var(--{p}-a2)); color:var(--{p}-bg); }}
    .{p}-s7 {{ grid-column:span 7; }} .{p}-s5 {{ grid-column:span 5; }} .{p}-s4 {{ grid-column:span 4; }} .{p}-s8 {{ grid-column:span 8; }}
    @media (max-width:820px) {{ .{p}-s7,.{p}-s5,.{p}-s4,.{p}-s8 {{ grid-column:span 12; }} .{p}-nav {{ display:none; }} }}
    .{p}-metrics {{ margin-top:4rem; display:grid; grid-template-columns:repeat(auto-fit,minmax(200px,1fr)); gap:1.2rem; padding:2.2rem; border-radius:20px; background:var(--{p}-sf); border:1px solid var(--{p}-bd); }}
    .{p}-metrics strong {{ display:block; font-family:'{disp}',sans-serif; font-size:2.4rem; color:var(--{p}-acc); }}
    .{p}-cta {{ margin-top:4rem; padding:3rem; border-radius:24px; border:1px solid var(--{p}-bd); background:var(--{p}-sf); display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:1.5rem; }}
    .{p}-ft {{ border-top:1px solid var(--{p}-bd); padding:2.5rem 4vw; display:flex; justify-content:space-between; flex-wrap:wrap; gap:1rem; font-family:'{mono_f}',monospace; font-size:0.78rem; color:var(--{p}-mut); }}
  </style>
</head>
<body>
  <header class="{p}-hd">
    <b>{brand}</b>
    <nav class="{p}-nav"><a href="#features">Features</a><a href="#metrics">Metrics</a><a href="#launch">Launch</a></nav>
    <button class="{p}-btn">Get Access</button>
  </header>
  <main class="{p}-main">
    <section class="{p}-hero">
      <small style="font-family:'{mono_f}',monospace;color:var(--{p}-acc);letter-spacing:0.14em">{dt.upper()} PLATFORM</small>
      <h1>{site['title']}</h1>
      <p>Built for high-velocity {dt} teams demanding clarity, speed, and unmistakable brand craft.</p>
    </section>
    <section id="features" class="{p}-bento">
      <article class="{p}-card {p}-s7 hi"><small>01 / WORKFLOW</small><div><h2>Unified Operations</h2><p>Streamline complex {dt} workflows with zero friction.</p></div></article>
      <article class="{p}-card {p}-s5"><small>02 / SPEED</small><div><h2>Sub-20ms Core</h2><p>Instant state updates engineered for mission-critical teams.</p></div></article>
      <article class="{p}-card {p}-s4"><small>03 / SECURITY</small><div><h2>Enterprise Ready</h2><p>SOC-2 controls, audit logs, and granular roles built in.</p></div></article>
      <article class="{p}-card {p}-s8"><small>04 / SCALE</small><div><h2>Designed to Grow</h2><p>Modular architecture adapting cleanly from seed teams to global deployments.</p></div></article>
    </section>
    <section id="metrics" class="{p}-metrics">
      <div><strong>99.99%</strong><span>Global Uptime SLA</span></div>
      <div><strong>4.8x</strong><span>Faster Shipping Cadence</span></div>
      <div><strong>140+</strong><span>Enterprise Teams</span></div>
    </section>
    <section id="launch" class="{p}-cta">
      <div><h2 style="font-family:'{disp}',sans-serif;font-size:2rem">Start building with {brand}</h2><p style="color:var(--{p}-mut);margin-top:0.4rem">Deploy in minutes with dedicated onboarding support.</p></div>
      <button class="{p}-btn">Book Live Demo</button>
    </section>
  </main>
  <footer class="{p}-ft"><span>&copy; 2026 {brand}</span><span>{dt.upper()} · ALL RIGHTS RESERVED</span></footer>
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.12.7/dist/gsap.min.js"></script>
  <script>
    gsap.from('.{p}-hero h1, .{p}-hero p', {{ y:24, opacity:0, stagger:0.1, duration:0.75, ease:'power3.out' }});
    gsap.from('.{p}-card', {{ y:20, opacity:0, stagger:0.08, duration:0.65, delay:0.15, ease:'power2.out' }});
    gsap.from('.{p}-metrics > div', {{ y:16, opacity:0, stagger:0.08, duration:0.6, delay:0.25, ease:'power2.out' }});
  </script>
</body>
</html>"""

    if v == 1:
        return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{site['title']} — Editorial Monograph</title>
  <link href="{f_url}" rel="stylesheet" />
  <style>
    :root {{ --{p}-bg:{t['bg']}; --{p}-sf:{t['surface']}; --{p}-ink:{t['ink']}; --{p}-mut:{t['muted']}; --{p}-acc:{t['accent']}; --{p}-a2:{t['accent_2']}; --{p}-bd:{t['border']}; }}
    * {{ box-sizing:border-box; margin:0; padding:0; }}
    body {{ background:var(--{p}-bg); color:var(--{p}-ink); font-family:'{body_f}',sans-serif; }}
    .{p}-hd {{ display:flex; justify-content:space-between; align-items:center; padding:1.4rem 4vw; border-bottom:1px solid var(--{p}-bd); }}
    .{p}-hd b {{ font-family:'{disp}',sans-serif; letter-spacing:0.12em; }}
    .{p}-nav {{ display:flex; gap:1.8rem; }}
    .{p}-nav a {{ color:var(--{p}-mut); text-decoration:none; font-family:'{mono_f}',monospace; font-size:0.8rem; transition:color 0.25s ease; }}
    .{p}-nav a:hover {{ color:var(--{p}-acc); }}
    .{p}-grid {{ display:grid; grid-template-columns:260px 1fr; }}
    @media (max-width:860px) {{ .{p}-grid {{ grid-template-columns:1fr; }} .{p}-rail {{ position:static !important; height:auto !important; }} }}
    .{p}-rail {{ position:sticky; top:0; height:100vh; padding:2.4rem 1.8rem; border-right:1px solid var(--{p}-bd); background:var(--{p}-sf); display:flex; flex-direction:column; justify-content:space-between; }}
    .{p}-body {{ padding:clamp(2rem,5vw,4.5rem); max-width:960px; display:grid; gap:3.8rem; }}
    .{p}-body h1 {{ font-family:'{disp}',sans-serif; font-size:clamp(2.8rem,6vw,5.4rem); line-height:0.94; letter-spacing:-0.03em; margin:0.8rem 0 1.2rem; }}
    .{p}-body p {{ color:var(--{p}-mut); line-height:1.7; max-width:54ch; }}
    .{p}-cols {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(250px,1fr)); gap:1.4rem; }}
    .{p}-col {{ padding:1.8rem; border-radius:16px; border:1px solid var(--{p}-bd); background:var(--{p}-sf); box-shadow:0 12px 30px rgba(0,0,0,0.06); transition:transform 0.3s ease, border-color 0.3s ease; }}
    .{p}-col:hover {{ transform:translateY(-4px); border-color:var(--{p}-acc); }}
    .{p}-col h3 {{ font-family:'{disp}',sans-serif; color:var(--{p}-acc); margin-bottom:0.5rem; font-size:1.35rem; }}
    .{p}-quote {{ padding:2.4rem; border-left:3px solid var(--{p}-acc); background:var(--{p}-sf); border-radius:0 16px 16px 0; }}
    .{p}-ft {{ border-top:1px solid var(--{p}-bd); padding:2.4rem 4vw; display:flex; justify-content:space-between; flex-wrap:wrap; gap:1rem; font-family:'{mono_f}',monospace; font-size:0.76rem; color:var(--{p}-mut); }}
  </style>
</head>
<body>
  <header class="{p}-hd"><b>{brand}</b><nav class="{p}-nav"><a href="#overview">Overview</a><a href="#pillars">Pillars</a><a href="#proof">Proof</a><a href="#contact">Contact</a></nav></header>
  <div class="{p}-grid">
    <aside class="{p}-rail">
      <div><strong style="font-family:'{disp}',sans-serif;font-size:1.1rem">{brand}</strong><p style="margin-top:0.5rem;color:var(--{p}-mut);font-size:0.88rem">{dt.title()}</p></div>
      <div style="font-family:'{mono_f}',monospace;font-size:0.74rem;color:var(--{p}-mut)">EDITION 2026</div>
    </aside>
    <main class="{p}-body">
      <section id="overview">
        <small style="font-family:'{mono_f}',monospace;color:var(--{p}-acc);letter-spacing:0.14em">{dt.upper()}</small>
        <h1>{site['title']}</h1>
        <p>Authoritative {dt} craft balancing generous whitespace, editorial typography, and measured interactive polish.</p>
      </section>
      <section id="pillars" class="{p}-cols">
        <article class="{p}-col"><h3>01 / Precision Craft</h3><p>Every detail tuned for immediate executive trust and clarity.</p></article>
        <article class="{p}-col"><h3>02 / Tactile Depth</h3><p>Subtle hover elevation and crisp surface contrast across light and dark viewports.</p></article>
      </section>
      <section id="proof" class="{p}-quote">
        <p style="font-size:1.25rem;color:var(--{p}-ink)">"Working with {brand} transformed how clients perceive our {dt} flagship within the first week."</p>
      </section>
      <section id="contact">
        <h2 style="font-family:'{disp}',sans-serif;font-size:2rem;margin-bottom:0.6rem">Commission Your Next Release</h2>
        <p>Direct senior collaboration from concept through production launch.</p>
      </section>
    </main>
  </div>
  <footer class="{p}-ft"><span>&copy; 2026 {brand}</span><span>{dt.upper()} MONOGRAPH</span></footer>
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.12.7/dist/gsap.min.js"></script>
  <script>
    gsap.from('.{p}-body section', {{ y:22, opacity:0, stagger:0.11, duration:0.75, ease:'power3.out' }});
    gsap.from('.{p}-col', {{ y:16, opacity:0, stagger:0.1, duration:0.65, delay:0.2, ease:'power2.out' }});
  </script>
</body>
</html>"""

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{site['title']} — {dt.title()}</title>
  <link href="{f_url}" rel="stylesheet" />
  <style>
    :root {{ --{p}-bg:{t['bg']}; --{p}-sf:{t['surface']}; --{p}-ink:{t['ink']}; --{p}-mut:{t['muted']}; --{p}-acc:{t['accent']}; --{p}-a2:{t['accent_2']}; --{p}-bd:{t['border']}; }}
    * {{ box-sizing:border-box; margin:0; padding:0; }}
    body {{ background:var(--{p}-bg); color:var(--{p}-ink); font-family:'{body_f}',sans-serif; }}
    .{p}-hd {{ display:flex; justify-content:space-between; align-items:center; padding:1.4rem 4vw; border-bottom:1px solid var(--{p}-bd); }}
    .{p}-nav {{ display:flex; gap:1.6rem; }}
    .{p}-nav a {{ color:var(--{p}-mut); text-decoration:none; font-size:0.9rem; transition:color 0.25s ease; }}
    .{p}-nav a:hover {{ color:var(--{p}-acc); }}
    .{p}-wrap {{ max-width:1160px; margin:0 auto; padding:3.5rem 4vw 5rem; }}
    .{p}-split {{ display:grid; grid-template-columns:1.2fr 0.8fr; gap:3rem; align-items:center; padding-bottom:3.5rem; border-bottom:1px solid var(--{p}-bd); }}
    @media (max-width:820px) {{ .{p}-split {{ grid-template-columns:1fr; }} }}
    .{p}-split h1 {{ font-family:'{disp}',sans-serif; font-size:clamp(2.6rem,5.8vw,5rem); line-height:0.95; letter-spacing:-0.03em; margin:0.8rem 0 1.1rem; }}
    .{p}-split p {{ color:var(--{p}-mut); line-height:1.65; }}
    .{p}-panel {{ background:var(--{p}-sf); border:1px solid var(--{p}-bd); border-radius:18px; padding:1.8rem; box-shadow:0 18px 40px rgba(0,0,0,0.08); display:grid; gap:1rem; }}
    .{p}-row {{ display:grid; grid-template-columns:56px 1fr auto; gap:1rem; align-items:center; padding:1.4rem 0.6rem; border-bottom:1px solid var(--{p}-bd); transition:transform 0.25s ease, border-color 0.25s ease; }}
    .{p}-row:hover {{ transform:translateX(8px); border-color:var(--{p}-acc); }}
    .{p}-row strong {{ font-family:'{disp}',sans-serif; font-size:1.45rem; }}
    .{p}-row span {{ font-family:'{mono_f}',monospace; font-size:0.75rem; color:var(--{p}-mut); }}
    .{p}-cta {{ margin-top:4rem; padding:2.6rem; border-radius:20px; background:linear-gradient(135deg,var(--{p}-sf),var(--{p}-bg)); border:1px solid var(--{p}-bd); display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:1rem; }}
    .{p}-btn {{ padding:0.8rem 1.6rem; border-radius:999px; border:none; background:var(--{p}-acc); color:var(--{p}-bg); font-family:'{mono_f}',monospace; font-weight:700; cursor:pointer; transition:transform 0.25s ease; }}
    .{p}-btn:hover {{ transform:translateY(-2px); }}
    .{p}-ft {{ border-top:1px solid var(--{p}-bd); padding:2.4rem 4vw; display:flex; justify-content:space-between; flex-wrap:wrap; gap:1rem; font-family:'{mono_f}',monospace; font-size:0.76rem; color:var(--{p}-mut); }}
  </style>
</head>
<body>
  <header class="{p}-hd"><b style="font-family:'{disp}',sans-serif;letter-spacing:0.1em">{brand}</b><nav class="{p}-nav"><a href="#capabilities">Capabilities</a><a href="#results">Results</a><a href="#start">Start</a></nav></header>
  <main class="{p}-wrap">
    <section class="{p}-split">
      <div>
        <small style="font-family:'{mono_f}',monospace;color:var(--{p}-acc);letter-spacing:0.14em">{dt.upper()}</small>
        <h1>{site['title']}</h1>
        <p>Swiss-precision {dt} experience built for immediate clarity, lasting trust, and disciplined motion.</p>
      </div>
      <div class="{p}-panel">
        <div><small style="color:var(--{p}-mut)">RELIABILITY</small><div style="font-family:'{disp}',sans-serif;font-size:2rem;color:var(--{p}-acc)">99.98%</div></div>
        <div><small style="color:var(--{p}-mut)">RESPONSE</small><div style="font-family:'{disp}',sans-serif;font-size:2rem;color:var(--{p}-a2)">18ms</div></div>
      </div>
    </section>
    <section id="capabilities" style="margin-top:3rem">
      <div class="{p}-row"><span>01</span><strong>Modular Architecture</strong><span>PRODUCTION READY</span></div>
      <div class="{p}-row"><span>02</span><strong>Global Edge Delivery</strong><span>LOW LATENCY</span></div>
      <div class="{p}-row"><span>03</span><strong>Zero-Friction Onboarding</strong><span>5 MIN SETUP</span></div>
    </section>
    <section id="results" style="margin-top:3.5rem;display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:1.2rem">
      <div class="{p}-panel"><h3>Enterprise Security</h3><p style="color:var(--{p}-mut)">End-to-end encryption and automated compliance reporting.</p></div>
      <div class="{p}-panel"><h3>Real-Time Analytics</h3><p style="color:var(--{p}-mut)">Live telemetry dashboards built for modern {dt} leaders.</p></div>
    </section>
    <section id="start" class="{p}-cta">
      <div><h2 style="font-family:'{disp}',sans-serif">Ready to upgrade your {dt}?</h2><p style="color:var(--{p}-mut)">Talk directly with our engineering team.</p></div>
      <button class="{p}-btn">Schedule Walkthrough</button>
    </section>
  </main>
  <footer class="{p}-ft"><span>&copy; 2026 {brand}</span><span>{dt.upper()} · GLOBAL</span></footer>
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.12.7/dist/gsap.min.js"></script>
  <script>
    gsap.from('.{p}-split h1, .{p}-split p', {{ y:20, opacity:0, stagger:0.1, duration:0.7, ease:'power3.out' }});
    gsap.from('.{p}-row', {{ x:-16, opacity:0, stagger:0.09, duration:0.65, delay:0.15, ease:'power2.out' }});
  </script>
</body>
</html>"""


def render_crazy_html(site: dict, variant: int) -> str:
    t = site["tokens"]
    idx = int(hashlib.md5(site["slug"].encode()).hexdigest(), 16)
    disp, body_f, mono_f, f_url = FONT_PAIRS[idx % len(FONT_PAIRS)]
    brand = site["slug"].replace("_", " ").upper()
    prefix = site["slug"][:4]
    dt = site["domain_type"]
    v = variant % 3

    if v == 0:
        # C0: Interactive GPU Particle Wave Field + 4 Acts + Footer + Lenis + Scrubbed ScrollTrigger
        return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{site['title']} — 3D Particle Experience</title>
  <link href="{f_url}" rel="stylesheet" />
  <style>
    :root {{ --{prefix}-bg:{t['bg']}; --{prefix}-sf:{t['surface']}; --{prefix}-ink:{t['ink']}; --{prefix}-mut:{t['muted']}; --{prefix}-acc:{t['accent']}; --{prefix}-a2:{t['accent_2']}; --{prefix}-bd:{t['border']}; }}
    * {{ box-sizing:border-box; margin:0; padding:0; }}
    body {{ background:var(--{prefix}-bg); color:var(--{prefix}-ink); font-family:'{body_f}',sans-serif; overflow-x:hidden; }}
    #{prefix}-gl {{ position:fixed; inset:0; width:100vw; height:100vh; z-index:0; pointer-events:none; }}
    .{prefix}-hd {{ position:fixed; top:0; left:0; right:0; z-index:30; display:flex; justify-content:space-between; align-items:center; padding:1.25rem 4vw; border-bottom:1px solid var(--{prefix}-bd); backdrop-filter:blur(12px); }}
    .{prefix}-nav {{ display:flex; gap:1.5rem; font-family:'{mono_f}',monospace; font-size:0.75rem; }}
    .{prefix}-nav a {{ color:var(--{prefix}-mut); text-decoration:none; transition:color 0.25s; }}
    .{prefix}-nav a:hover {{ color:var(--{prefix}-acc); }}
    main {{ position:relative; z-index:10; }}
    .{prefix}-act {{ min-height:95vh; display:flex; align-items:center; padding:6rem 6vw; }}
    .{prefix}-act:nth-of-type(even) {{ justify-content:flex-end; }}
    .{prefix}-box {{ max-width:540px; padding:2.4rem; border-radius:22px; border:1px solid var(--{prefix}-bd); background:color-mix(in srgb,var(--{prefix}-sf) 80%,transparent); backdrop-filter:blur(16px); }}
    .{prefix}-box h1, .{prefix}-box h2 {{ font-family:'{disp}',sans-serif; font-size:clamp(2.3rem,5vw,4.5rem); line-height:0.95; letter-spacing:-0.03em; margin:0.7rem 0 1rem; }}
    .{prefix}-box em {{ color:var(--{prefix}-a2); font-style:italic; }}
    .{prefix}-box p {{ color:var(--{prefix}-mut); line-height:1.7; }}
    @media (max-width:780px) {{ .{prefix}-nav {{ display:none; }} }}
    .{prefix}-ft {{ position:relative; z-index:10; border-top:1px solid var(--{prefix}-bd); padding:2.5rem 6vw; display:flex; justify-content:space-between; flex-wrap:wrap; gap:1rem; font-family:'{mono_f}',monospace; font-size:0.76rem; color:var(--{prefix}-mut); background:var(--{prefix}-bg); }}
  </style>
  <script type="importmap">{{ "imports": {{ "three": "https://unpkg.com/three@0.170.0/build/three.module.js" }} }}</script>
</head>
<body>
  <canvas id="{prefix}-gl"></canvas>
  <header class="{prefix}-hd"><b style="font-family:'{disp}',sans-serif;letter-spacing:0.12em">{brand}</b><nav class="{prefix}-nav"><a href="#a1">Origin</a><a href="#a2">Field</a><a href="#a3">Motion</a><a href="#a4">Launch</a></nav></header>
  <main>
    <section id="a1" class="{prefix}-act"><div class="{prefix}-box"><small style="color:var(--{prefix}-acc);font-family:'{mono_f}',monospace">01 / {dt.upper()}</small><h1>{site['title']}</h1><p>An atmospheric 3D particle world crafted for next-generation {dt} storytelling.</p></div></section>
    <section id="a2" class="{prefix}-act"><div class="{prefix}-box"><small style="color:var(--{prefix}-acc);font-family:'{mono_f}',monospace">02 / HORIZON</small><h2>Living <em>Particle</em> Field.</h2><p>Thousands of GPU-animated points respond to scroll velocity and pointer tilt at a locked 60fps.</p></div></section>
    <section id="a3" class="{prefix}-act"><div class="{prefix}-box"><small style="color:var(--{prefix}-acc);font-family:'{mono_f}',monospace">03 / CHOREOGRAPHY</small><h2>Silky <em>Inertia</em> Control.</h2><p>Lenis wheel physics syncs directly with scrubbed GSAP ScrollTrigger camera arcs.</p></div></section>
    <section id="a4" class="{prefix}-act"><div class="{prefix}-box"><small style="color:var(--{prefix}-acc);font-family:'{mono_f}',monospace">04 / FINALE</small><h2>Enter <em>{brand}</em>.</h2><p>Built end-to-end with bespoke typography, responsive framing, and interactive WebGL depth.</p></div></section>
  </main>
  <footer class="{prefix}-ft"><span>&copy; 2026 {brand}</span><span>INTERACTIVE 3D · {dt.upper()}</span></footer>
  <script src="https://cdn.jsdelivr.net/npm/lenis@1.1.18/dist/lenis.min.js"></script>
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.12.7/dist/gsap.min.js"></script>
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.12.7/dist/ScrollTrigger.min.js"></script>
  <script type="module">
    import * as THREE from 'three';
    const lenis = new Lenis({{ duration:1.2 }}); lenis.on('scroll', ScrollTrigger.update); gsap.ticker.add(t => lenis.raf(t*1000)); gsap.ticker.lagSmoothing(0);
    const canvas = document.getElementById('{prefix}-gl');
    const renderer = new THREE.WebGLRenderer({{ canvas, antialias:true }});
    renderer.setPixelRatio(Math.min(devicePixelRatio,2)); renderer.setSize(innerWidth,innerHeight);
    const scene = new THREE.Scene(); scene.background = new THREE.Color({t['three_bg']});
    const camera = new THREE.PerspectiveCamera(48, innerWidth/innerHeight, 0.1, 100); camera.position.set(0,2.4,7.5);
    const {prefix}C = {48 + (idx % 16)}, {prefix}R = {32 + (idx % 12)}, {prefix}N = {prefix}C * {prefix}R;
    const {prefix}P = new Float32Array({prefix}N * 3);
    for (let i=0;i<{prefix}C;i++) for (let j=0;j<{prefix}R;j++) {{ const k=(i*{prefix}R+j)*3; {prefix}P[k]=(i-{prefix}C/2)*0.32; {prefix}P[k+1]=0; {prefix}P[k+2]=(j-{prefix}R/2)*0.32; }}
    const {prefix}G = new THREE.BufferGeometry(); {prefix}G.setAttribute('position', new THREE.BufferAttribute({prefix}P, 3));
    const {prefix}Pts = new THREE.Points({prefix}G, new THREE.PointsMaterial({{ color:{t['three_key']}, size:0.065, transparent:true, opacity:0.86 }}));
    scene.add({prefix}Pts);
    const ptr = {{ x:0, y:0 }};
    window.addEventListener('pointermove', (e) => {{ ptr.x = (e.clientX/innerWidth - 0.5)*1.4; ptr.y = (e.clientY/innerHeight - 0.5)*0.8; }});
    gsap.registerPlugin(ScrollTrigger);
    gsap.to(camera.position, {{ x:2.4, y:1.1, z:4.8, scrollTrigger:{{ trigger:'main', start:'top top', end:'bottom bottom', scrub:1.2 }} }});
    const clk = new THREE.Clock();
    (function loop(){{
      requestAnimationFrame(loop);
      const s = clk.getElapsedTime(), arr = {prefix}G.attributes.position.array;
      for (let i=0;i<{prefix}N;i++) {{ const x=arr[i*3], z=arr[i*3+2]; arr[i*3+1] = Math.sin(x*0.6+s)*0.55 + Math.cos(z*0.5+s*0.8)*0.45; }}
      {prefix}G.attributes.position.needsUpdate = true;
      {prefix}Pts.rotation.y = ptr.x * 0.25;
      camera.lookAt(0,0,0); renderer.render(scene,camera);
    }})();
    window.addEventListener('resize', () => {{ camera.aspect=innerWidth/innerHeight; camera.updateProjectionMatrix(); renderer.setSize(innerWidth,innerHeight); }});
  </script>
</body>
</html>"""

    if v == 1:
        # C1: Full-Bleed GLSL Liquid Shader Hero + 4 Sections + Footer + Lenis + Scrubbed ScrollTrigger
        return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{site['title']} — GLSL Shader Showcase</title>
  <link href="{f_url}" rel="stylesheet" />
  <style>
    :root {{ --{prefix}-bg:{t['bg']}; --{prefix}-sf:{t['surface']}; --{prefix}-ink:{t['ink']}; --{prefix}-mut:{t['muted']}; --{prefix}-acc:{t['accent']}; --{prefix}-a2:{t['accent_2']}; --{prefix}-bd:{t['border']}; }}
    * {{ box-sizing:border-box; margin:0; padding:0; }}
    body {{ background:var(--{prefix}-bg); color:var(--{prefix}-ink); font-family:'{body_f}',sans-serif; overflow-x:hidden; }}
    .{prefix}-hd {{ position:fixed; top:0; left:0; right:0; z-index:30; display:flex; justify-content:space-between; align-items:center; padding:1.2rem 5vw; backdrop-filter:blur(12px); border-bottom:1px solid var(--{prefix}-bd); }}
    .{prefix}-nav {{ display:flex; gap:1.5rem; font-family:'{mono_f}',monospace; font-size:0.76rem; }}
    .{prefix}-nav a {{ color:var(--{prefix}-ink); text-decoration:none; opacity:0.8; transition:opacity 0.25s; }}
    .{prefix}-nav a:hover {{ opacity:1; color:var(--{prefix}-acc); }}
    .hero-{prefix} {{ position:relative; min-height:100vh; display:grid; place-items:center start; padding:6rem 6vw; overflow:hidden; }}
    #sh-{prefix} {{ position:absolute; inset:0; width:100%; height:100%; z-index:0; }}
    .scrim-{prefix} {{ position:relative; z-index:2; max-width:780px; }}
    .scrim-{prefix} h1 {{ font-family:'{disp}',sans-serif; font-size:clamp(3rem,8.5vw,7.4rem); line-height:0.9; letter-spacing:-0.03em; margin-bottom:1.4rem; }}
    .scrim-{prefix} p {{ color:var(--{prefix}-ink); opacity:0.86; max-width:50ch; line-height:1.65; margin-bottom:2rem; }}
    .mag-{prefix} {{ padding:0.95rem 2rem; border-radius:999px; border:none; background:var(--{prefix}-acc); color:var(--{prefix}-bg); font-family:'{mono_f}',monospace; font-weight:700; cursor:pointer; transition:transform 0.25s ease; }}
    .mag-{prefix}:hover {{ transform:scale(1.05); }}
    .grid-{prefix} {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(260px,1fr)); gap:1.3rem; padding:5rem 6vw; max-width:1240px; margin:0 auto; }}
    .tile-{prefix} {{ background:var(--{prefix}-sf); border:1px solid var(--{prefix}-bd); border-radius:18px; padding:2rem; box-shadow:0 16px 36px rgba(0,0,0,0.12); }}
    .tile-{prefix} h3 {{ font-family:'{disp}',sans-serif; font-size:1.45rem; color:var(--{prefix}-a2); margin-bottom:0.6rem; }}
    .tile-{prefix} p {{ color:var(--{prefix}-mut); line-height:1.6; }}
    @media (max-width:780px) {{ .{prefix}-nav {{ display:none; }} }}
    .{prefix}-ft {{ border-top:1px solid var(--{prefix}-bd); padding:2.5rem 6vw; display:flex; justify-content:space-between; flex-wrap:wrap; gap:1rem; font-family:'{mono_f}',monospace; font-size:0.76rem; color:var(--{prefix}-mut); }}
  </style>
  <script type="importmap">{{ "imports": {{ "three": "https://unpkg.com/three@0.170.0/build/three.module.js" }} }}</script>
</head>
<body>
  <header class="{prefix}-hd"><b style="font-family:'{disp}',sans-serif;letter-spacing:0.12em">{brand}</b><nav class="{prefix}-nav"><a href="#craft">Craft</a><a href="#vision">Vision</a><a href="#launch">Launch</a></nav></header>
  <main>
    <section class="hero-{prefix}">
      <canvas id="sh-{prefix}"></canvas>
      <div class="scrim-{prefix}">
        <h1>{site['title']}</h1>
        <p>Cursor-reactive GLSL liquid light canvas engineered for bold {dt} launches.</p>
        <button class="mag-{prefix}">Explore {brand}</button>
      </div>
    </section>
    <section id="craft" class="grid-{prefix}">
      <article class="tile-{prefix}"><h3>01 / Real-Time GLSL</h3><p>Domain-warped fragment shaders flow smoothly across every viewport size.</p></article>
      <article class="tile-{prefix}"><h3>02 / Tactile Physics</h3><p>Elastic hover motion paired with silky Lenis scroll momentum.</p></article>
      <article class="tile-{prefix}"><h3>03 / Editorial Scale</h3><p>Monumental {disp} headlines calibrated for instant visual impact.</p></article>
    </section>
    <section id="vision" style="padding:4rem 6vw;max-width:1100px;margin:0 auto">
      <h2 style="font-family:'{disp}',sans-serif;font-size:clamp(2.2rem,5vw,4rem);line-height:0.98">Designed for Unforgettable {dt.title()} Launches.</h2>
    </section>
    <section id="launch" style="padding:4rem 6vw;border-top:1px solid var(--{prefix}-bd);display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:1rem">
      <strong style="font-family:'{disp}',sans-serif;font-size:1.6rem">Ready to Build with {brand}?</strong>
      <button class="mag-{prefix}">Start Project</button>
    </section>
  </main>
  <footer class="{prefix}-ft"><span>&copy; 2026 {brand}</span><span>GLSL WEBGL · {dt.upper()}</span></footer>
  <script src="https://cdn.jsdelivr.net/npm/lenis@1.1.18/dist/lenis.min.js"></script>
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.12.7/dist/gsap.min.js"></script>
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.12.7/dist/ScrollTrigger.min.js"></script>
  <script type="module">
    import * as THREE from 'three';
    const lenis = new Lenis({{ duration:1.15 }}); lenis.on('scroll', ScrollTrigger.update); gsap.ticker.add(t => lenis.raf(t*1000)); gsap.ticker.lagSmoothing(0);
    const {prefix}El = document.getElementById('sh-{prefix}');
    const {prefix}Ren = new THREE.WebGLRenderer({{ canvas:{prefix}El, antialias:true }}); {prefix}Ren.setSize(innerWidth,innerHeight);
    const {prefix}Sc = new THREE.Scene(), {prefix}Cam = new THREE.OrthographicCamera(-1,1,1,-1,0,1);
    const {prefix}U = {{ uT:{{value:0}}, uM:{{value:new THREE.Vector2(0.5,0.5)}}, uA:{{value:new THREE.Color('{t['bg']}')}}, uB:{{value:new THREE.Color('{t['accent']}')}}, uC:{{value:new THREE.Color('{t['accent_2']}')}} }};
    {prefix}Sc.add(new THREE.Mesh(new THREE.PlaneGeometry(2,2), new THREE.ShaderMaterial({{
      uniforms:{prefix}U,
      vertexShader:`varying vec2 vU; void main(){{ vU=uv; gl_Position=vec4(position,1.0); }}`,
      fragmentShader:`uniform float uT; uniform vec2 uM; uniform vec3 uA,uB,uC; varying vec2 vU; void main(){{ float w=0.5+0.5*sin(vU.x*{4 + (idx % 4)}.0+uT+uM.x*2.0+sin(vU.y*{3 + (idx % 3)}.0-uT*0.7+uM.y*2.0)); vec3 col=mix(uA,uB,smoothstep(0.2,0.8,w)*0.55); col=mix(col,uC,smoothstep(0.7,0.98,w)*0.45); gl_FragColor=vec4(col,1.0); }}`
    }})));
    window.addEventListener('pointermove', (e)=>{{ {prefix}U.uM.value.set(e.clientX/innerWidth, 1.0-e.clientY/innerHeight); }});
    gsap.registerPlugin(ScrollTrigger);
    gsap.from('.tile-{prefix}', {{ y:50, opacity:0, stagger:0.12, scrollTrigger:{{ trigger:'.grid-{prefix}', start:'top 82%', end:'top 35%', scrub:1 }} }});
    const {prefix}Clk = new THREE.Clock();
    (function run(){{ requestAnimationFrame(run); {prefix}U.uT.value={prefix}Clk.getElapsedTime(); {prefix}Ren.render({prefix}Sc,{prefix}Cam); }})();
    window.addEventListener('resize', () => {prefix}Ren.setSize(innerWidth,innerHeight));
  </script>
</body>
</html>"""

    # C2: Sticky Scroll-Over Overlapping Curtain Layers + 4 Sections + Footer + Lenis
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{site['title']} — Scroll-Over Storytelling</title>
  <link href="{f_url}" rel="stylesheet" />
  <style>
    :root {{ --{prefix}-1:{t['bg']}; --{prefix}-2:{t['surface']}; --{prefix}-3:{t['accent']}; --{prefix}-4:{t['accent_2']}; --{prefix}-ink:{t['ink']}; --{prefix}-mut:{t['muted']}; --{prefix}-bd:{t['border']}; }}
    * {{ box-sizing:border-box; margin:0; padding:0; }}
    body {{ background:var(--{prefix}-1); color:var(--{prefix}-ink); font-family:'{body_f}',sans-serif; overflow-x:hidden; }}
    .bar-{prefix} {{ position:fixed; inset:0 0 auto 0; z-index:40; display:flex; justify-content:space-between; align-items:center; padding:1.3rem 5vw; mix-blend-mode:difference; color:#fff; font-family:'{mono_f}',monospace; font-size:0.76rem; }}
    .bar-{prefix} nav {{ display:flex; gap:1.4rem; }}
    .bar-{prefix} a {{ color:#fff; text-decoration:none; transition:opacity 0.25s; }}
    .bar-{prefix} a:hover {{ opacity:0.65; }}
    .curtain-{prefix} {{ position:sticky; top:0; min-height:100vh; display:grid; align-content:center; padding:6rem 7vw; box-shadow:0 -20px 60px rgba(0,0,0,0.35); }}
    .{prefix}-l1 {{ background:var(--{prefix}-1); z-index:1; }}
    .{prefix}-l2 {{ background:var(--{prefix}-2); z-index:2; }}
    .{prefix}-l3 {{ background:var(--{prefix}-3); color:var(--{prefix}-1); z-index:3; }}
    .{prefix}-l4 {{ background:var(--{prefix}-4); color:var(--{prefix}-1); z-index:4; }}
    .curtain-{prefix} h1, .curtain-{prefix} h2 {{ font-family:'{disp}',sans-serif; font-size:clamp(2.8rem,7.5vw,6.8rem); line-height:0.9; letter-spacing:-0.03em; max-width:13ch; margin-bottom:1.2rem; }}
    .curtain-{prefix} p {{ max-width:48ch; line-height:1.7; font-size:1.08rem; opacity:0.86; }}
    @media (max-width:780px) {{ .bar-{prefix} nav {{ display:none; }} }}
    .{prefix}-ft {{ position:relative; z-index:5; background:var(--{prefix}-1); border-top:1px solid var(--{prefix}-bd); padding:2.6rem 7vw; display:flex; justify-content:space-between; flex-wrap:wrap; gap:1rem; font-family:'{mono_f}',monospace; font-size:0.76rem; color:var(--{prefix}-mut); }}
  </style>
</head>
<body>
  <header class="bar-{prefix}"><span>{brand}</span><nav><a href="#s1">01</a><a href="#s2">02</a><a href="#s3">03</a><a href="#s4">04</a></nav></header>
  <main>
    <section id="s1" class="curtain-{prefix} {prefix}-l1"><h1>{site['title']}</h1><p>Bold editorial storytelling for modern {dt} experiences.</p></section>
    <section id="s2" class="curtain-{prefix} {prefix}-l2"><h2>Kinetic {dt.title()}.</h2><p>Each full-bleed chapter glides over the previous canvas with physical depth scaling.</p></section>
    <section id="s3" class="curtain-{prefix} {prefix}-l3"><h2>Unmistakable Color.</h2><p>High-impact color transitions driven smoothly by Lenis inertia and GSAP ScrollTrigger.</p></section>
    <section id="s4" class="curtain-{prefix} {prefix}-l4"><h2>Launch {brand}.</h2><p>Built end-to-end from hero curtain through final footer with zero generic templates.</p></section>
  </main>
  <footer class="{prefix}-ft"><span>&copy; 2026 {brand}</span><span>SCROLL-OVER STORY · {dt.upper()}</span></footer>
  <script src="https://cdn.jsdelivr.net/npm/lenis@1.1.18/dist/lenis.min.js"></script>
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.12.7/dist/gsap.min.js"></script>
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.12.7/dist/ScrollTrigger.min.js"></script>
  <script>
    const {prefix}Len = new Lenis({{ duration:{1.1 + (idx % 4) * 0.05:.2f} }}); {prefix}Len.on('scroll', ScrollTrigger.update); gsap.ticker.add(t => {prefix}Len.raf(t*1000)); gsap.ticker.lagSmoothing(0);
    gsap.registerPlugin(ScrollTrigger);
    const {prefix}Secs = gsap.utils.toArray('.curtain-{prefix}');
    {prefix}Secs.forEach((el,k)=>{{ if(k<{prefix}Secs.length-1) gsap.to(el,{{ scale:0.92, opacity:0.45, scrollTrigger:{{ trigger:{prefix}Secs[k+1], start:'top bottom', end:'top top', scrub:true }} }}); }});
    window.addEventListener('resize', () => ScrollTrigger.refresh());
  </script>
</body>
</html>"""


def make_dynamic_prompt(site: dict, variant: int) -> str:
    mode = site["mode"]
    t = site["tokens"]
    dt = site["domain_type"]
    tone = t["mode_tone"]
    if mode == "PROFESSIONAL":
        opts = [
            f"Build a complete end-to-end company website (header, nav, 4 sections, footer) for a {dt}. Professional {tone} palette ({t['bg']}, {t['accent']}), 2-3 subtle GSAP entrances, tactile hover states.",
            f"Design a full product-grade {dt} landing page from navbar to footer. Clean semantic HTML5, bold non-generic {tone} colors, restrained motion.",
            f"I'm launching a {dt} startup. Create a crisp, high-trust full-page HTML5 website with rich colors, hover micro-interactions, and a proper footer.",
        ]
    else:
        opts = [
            f"Go crazy and build a full end-to-end 3D/motion website (header, 4 sections, footer) for a {dt} with Three.js GLSL shaders or GPU particles, Lenis smooth scroll, and scrubbed GSAP ScrollTrigger.",
            f"Create an Awwwards-level end-to-end interactive {dt} launch page with bold {tone} colors ({t['bg']} / {t['accent']}), Lenis + ScrollTrigger choreography, and a full footer.",
            f"Build an unforgettable scroll-driven {dt} flagship from hero to footer using custom WebGL or scroll-over curtains—no TorusKnotGeometry, no boring templates.",
        ]
    return opts[(int(hashlib.md5(site["slug"].encode()).hexdigest(), 16) + variant) % len(opts)]


def build_record(site: dict, variant: int) -> dict:
    mode = site["mode"]
    t = site["tokens"]
    html = render_professional_v7(site, variant) if mode == "PROFESSIONAL" else render_crazy_v7(site, variant)
    response = (
        f"<!-- SOURCE: url={site['url']} domain={site['domain']} mode={mode} -->\n"
        f"### Art Direction — {site['title']}\n"
        f"- **Mode:** `{mode}` ({t['mode_tone']} theme)\n"
        f"- **Palette:** `--bg: {t['bg']}`, `--surface: {t['surface']}`, `--ink: {t['ink']}`, `--accent: {t['accent']}`, `--accent-2: {t['accent_2']}`\n"
        f"- **End-to-End Scope:** Sticky Header (3 nav links) + Full-Viewport Hero + Interactive Showcase + Asymmetric Story + Upfront Pricing + Named Reviews + Multi-Column Footer\n\n"
        f"```html\n{html}\n```"
    )
    return {
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": make_dynamic_prompt(site, variant)},
            {"role": "assistant", "content": response},
        ]
    }


def main() -> None:
    import argparse
    parser = argparse.ArgumentParser(description="Build AURA v7 full-scroll multi-section dataset")
    parser.add_argument("--from-cache", action="store_true", help="Reuse cached data/site_dna.json instead of re-scraping URLs")
    args = parser.parse_args()

    root = Path(__file__).resolve().parent
    data_dir = root / "data"
    urls = json.loads((root / "urls.json").read_text(encoding="utf-8"))
    figma_palettes = json.loads((data_dir / "figma_palettes.json").read_text(encoding="utf-8"))

    dna_path = data_dir / "site_dna.json"
    if args.from_cache and dna_path.exists():
        scraped = json.loads(dna_path.read_text(encoding="utf-8"))
    else:
        scraped = []
        with ThreadPoolExecutor(max_workers=10) as pool:
            futs = {pool.submit(scrape_site, e, figma_palettes): e["slug"] for e in urls}
            for fut in as_completed(futs):
                res = fut.result()
                if res:
                    scraped.append(res)
        order = {e["slug"]: i for i, e in enumerate(urls)}
        scraped.sort(key=lambda r: order.get(r["slug"], 999))
        dna_path.write_text(json.dumps(scraped, indent=2, ensure_ascii=False), encoding="utf-8")

    pro_sites = [s for s in scraped if s["mode"] == "PROFESSIONAL"]
    crazy_sites = [s for s in scraped if s["mode"] == "CRAZY"]
    val_sites = pro_sites[-3:] + crazy_sites[-3:]
    val_slugs = {s["slug"] for s in val_sites}
    train_sites = [s for s in scraped if s["slug"] not in val_slugs]

    with (data_dir / "train.jsonl").open("w", encoding="utf-8") as f:
        for i, s in enumerate(train_sites):
            f.write(json.dumps(build_record(s, i), ensure_ascii=False) + "\n")

    with (data_dir / "val.jsonl").open("w", encoding="utf-8") as f:
        for i, s in enumerate(val_sites):
            f.write(json.dumps(build_record(s, i + 1), ensure_ascii=False) + "\n")

    print(f"Built v7 full-scroll multi-section dataset ({len(scraped)}/{len(urls)} sites + {len(figma_palettes)} Figma palettes):")
    print(f"  -> data/train.jsonl ({len(train_sites)} unique sites)")
    print(f"  -> data/val.jsonl   ({len(val_sites)} unique held-out sites)")


if __name__ == "__main__":
    main()
