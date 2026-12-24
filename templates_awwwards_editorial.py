"""Six distilled Awwwards-caliber Editorial, Transition, Cinematography & Layout templates inspired by:
- ViV MGMT (curtain/clip-path transitions + cursor-following editorial roster preview)
- Nabil Issa (2.39:1 widescreen cinematography + live timecode HUD + filmic light-leak shader)
- Charles Leclerc (midnight navy/steel editorial monograph + asymmetric Swiss grid)
- Neutomni (alabaster/crimson agency + GSAP ScrollTrigger pinned 3D stacking card deck)
- Loopsii (warm charcoal + pistachio lime modular bento layout + interactive tabs)
- E-Cell RVU (warm ivory + founder amber + sky cyan startup summit + 3D prism hero)
"""


def build_awwwards_editorial_templates() -> list[dict]:
    examples = []

    # 7. ViV MGMT INSPIRED — Editorial Curtain Transitions & Floating Hover Preview Roster
    viv_html = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>ATELIER VIV — Photography Roster & Curtain Transitions</title>
  <link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,500;0,600;1,400&family=Plus+Jakarta+Sans:wght@400;500&display=swap" rel="stylesheet" />
  <style>
    :root {
      --bg: #0A0A0A;
      --ink: #F2ECE6;
      --sand: #CF936B;
      --sky: #A8C5D2;
      --muted: #7E7E7E;
      --border: rgba(242, 236, 230, 0.14);
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body { background: var(--bg); color: var(--ink); font-family: 'Plus Jakarta Sans', sans-serif; overflow-x: hidden; }
    .curtain {
      position: fixed; inset: 0; z-index: 60;
      background: var(--sand); transform-origin: top;
      display: grid; place-items: center; color: #0A0A0A;
      font-family: 'Cormorant Garamond', serif; font-size: 2.2rem; letter-spacing: 0.14em;
    }
    header {
      display: flex; justify-content: space-between; align-items: center;
      padding: 1.8rem clamp(1.5rem, 5vw, 4rem); border-bottom: 1px solid var(--border);
      font-size: 0.78rem; letter-spacing: 0.16em; text-transform: uppercase;
    }
    .roster-wrap { padding: 4rem clamp(1.5rem, 5vw, 4rem) 7rem; position: relative; }
    .roster-head {
      font-family: 'Cormorant Garamond', serif; font-size: clamp(2.8rem, 6.8vw, 6rem);
      font-weight: 500; line-height: 0.95; margin-bottom: 3.5rem;
    }
    .roster-head em { color: var(--sand); font-style: italic; }
    .roster-list { list-style: none; border-top: 1px solid var(--border); }
    .roster-item {
      display: grid; grid-template-columns: 70px 1fr auto; align-items: center;
      padding: 1.8rem 0; border-bottom: 1px solid var(--border); cursor: pointer;
      transition: padding-left 0.35s cubic-bezier(0.22, 1, 0.36, 1), color 0.3s ease;
    }
    .roster-item:hover { padding-left: 1.4rem; color: var(--sand); }
    .idx { font-size: 0.78rem; color: var(--muted); letter-spacing: 0.12em; }
    .name { font-family: 'Cormorant Garamond', serif; font-size: clamp(2rem, 4.2vw, 3.6rem); line-height: 1; }
    .role { font-size: 0.78rem; letter-spacing: 0.14em; text-transform: uppercase; color: var(--sky); }
    .float-preview {
      position: fixed; top: 0; left: 0; width: 290px; height: 370px;
      pointer-events: none; z-index: 40; border-radius: 14px; overflow: hidden;
      opacity: 0; transform: scale(0.86);
      box-shadow: 0 30px 70px rgba(0, 0, 0, 0.65);
    }
    .float-preview svg { width: 100%; height: 100%; display: block; }
  </style>
</head>
<body>
  <div class="curtain">ATELIER VIV</div>
  <header><span>ATELIER VIV MGMT</span><span>PARIS · NEW YORK · MILAN</span></header>
  <main class="roster-wrap">
    <h1 class="roster-head">Representing <em>Visual</em><br />Image Makers.</h1>
    <ul class="roster-list">
      <li class="roster-item" data-c1="#CF936B" data-c2="#2A1D15" data-label="STILL LIFE // 01"><span class="idx">01</span><span class="name">Camille Laurent</span><span class="role">Editorial & Fashion</span></li>
      <li class="roster-item" data-c1="#A8C5D2" data-c2="#13222B" data-label="PORTRAITURE // 02"><span class="idx">02</span><span class="name">Mateo Salgado</span><span class="role">Commercial Director</span></li>
      <li class="roster-item" data-c1="#D8B49A" data-c2="#261A18" data-label="ARCHITECTURE // 03"><span class="idx">03</span><span class="name">Hana Takahashi</span><span class="role">Set & Spatial Art</span></li>
      <li class="roster-item" data-c1="#93B2C1" data-c2="#101820" data-label="MOTION REEL // 04"><span class="idx">04</span><span class="name">Soren Lindqvist</span><span class="role">Cinematography</span></li>
    </ul>
  </main>
  <div class="float-preview" id="preview">
    <svg viewBox="0 0 290 370">
      <defs><radialGradient id="pg" cx="40%" cy="35%" r="72%"><stop id="s1" offset="0%" stop-color="#CF936B" /><stop id="s2" offset="100%" stop-color="#2A1D15" /></radialGradient></defs>
      <rect width="290" height="370" fill="url(#pg)" />
      <circle cx="145" cy="175" r="88" stroke="rgba(255,255,255,0.45)" fill="none" stroke-width="1.2" />
      <text id="plabel" x="20" y="342" fill="#F2ECE6" font-family="monospace" font-size="11" letter-spacing="2">STILL LIFE // 01</text>
    </svg>
  </div>
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.12.7/dist/gsap.min.js"></script>
  <script>
    // Page-load GSAP curtain wipe + staggered roster reveal
    gsap.timeline()
      .to('.curtain', { scaleY: 0, duration: 1.05, delay: 0.35, ease: 'power4.inOut' })
      .from('.roster-head, .roster-item', { y: 40, opacity: 0, stagger: 0.09, duration: 0.85, ease: 'power3.out' }, '-=0.45');

    const preview = document.getElementById('preview');
    const s1 = document.getElementById('s1'), s2 = document.getElementById('s2'), plabel = document.getElementById('plabel');
    const moveX = gsap.quickTo(preview, 'x', { duration: 0.45, ease: 'power3.out' });
    const moveY = gsap.quickTo(preview, 'y', { duration: 0.45, ease: 'power3.out' });

    window.addEventListener('pointermove', (e) => { moveX(e.clientX + 24); moveY(e.clientY - 185); });
    document.querySelectorAll('.roster-item').forEach((item) => {
      item.addEventListener('pointerenter', () => {
        s1.setAttribute('stop-color', item.dataset.c1);
        s2.setAttribute('stop-color', item.dataset.c2);
        plabel.textContent = item.dataset.label;
        gsap.to(preview, { opacity: 1, scale: 1, duration: 0.35, ease: 'power3.out' });
      });
      item.addEventListener('pointerleave', () => {
        gsap.to(preview, { opacity: 0, scale: 0.86, duration: 0.3, ease: 'power2.in' });
      });
    });
  </script>
</body>
</html>"""

    examples.append({
        "id": "aww_viv_transitions",
        "category": "awwwards_transitions",
        "palette": "viv_noir_sand",
        "prompt": "Create a commercial photography agency website inspired by vivmgmt.com with a gallery noir (#0A0A0A), warm terracotta sand (#CF936B), and dusty sky (#A8C5D2) palette, featuring a GSAP page-load curtain transition and a smooth cursor-following artwork preview on artist roster hover.",
        "response": (
            "### Art Direction — Atelier ViV (ViV MGMT-Inspired Transitions)\n"
            "- **Palette (Gallery Noir & Warm Sand):** `--bg: #0A0A0A`, `--sand: #CF936B`, `--sky: #A8C5D2`, `--ink: #F2ECE6`\n"
            "- **GSAP Transitions:** Full-screen `scaleY` curtain wipe (`power4.inOut`) + `gsap.quickTo` spring-smoothed floating hover preview card.\n\n"
            f"```html\n{viv_html}\n```"
        ),
    })

    # 8. NABIL ISSA INSPIRED — 2.39:1 Widescreen Cinematography & Storyboard Storytelling
    nabil_html = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>NABIL STUDIO — 2.39:1 Widescreen Cinematography Reel</title>
  <link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=Instrument+Serif:ital@0;1&family=Plus+Jakarta+Sans:wght@400;500&display=swap" rel="stylesheet" />
  <style>
    :root {
      --bg: #080808;
      --surface: #121212;
      --ink: #F1F1F1;
      --rec: #E10000;
      --muted: #848484;
      --border: rgba(241, 241, 241, 0.14);
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body { background: var(--bg); color: var(--ink); font-family: 'Plus Jakarta Sans', sans-serif; overflow-x: hidden; }
    .cinema-hud {
      position: fixed; top: 0; left: 0; right: 0; z-index: 30;
      display: flex; justify-content: space-between; align-items: center;
      padding: 1.2rem clamp(1.5rem, 5vw, 4rem);
      font-family: 'IBM Plex Mono', monospace; font-size: 0.74rem; letter-spacing: 0.14em;
      background: linear-gradient(180deg, rgba(8,8,8,0.9), transparent);
    }
    .rec-dot { display: inline-block; width: 8px; height: 8px; border-radius: 50%; background: var(--rec); margin-right: 0.55rem; box-shadow: 0 0 12px var(--rec); }
    .scene-block {
      min-height: 100vh; display: grid; place-items: center;
      padding: 6rem clamp(1.5rem, 6vw, 5rem);
    }
    .anamorphic-frame {
      width: min(1140px, 100%);
      aspect-ratio: 2.39 / 1;
      border-radius: 10px;
      border: 1px solid var(--border);
      position: relative;
      overflow: hidden;
      background: #0d0d0d;
      display: grid;
      place-items: end start;
      padding: clamp(1.5rem, 4vw, 3rem);
    }
    .frame-bg {
      position: absolute; inset: 0; z-index: 0;
      background: radial-gradient(circle at 70% 35%, rgba(225, 0, 0, 0.34), transparent 55%),
                  radial-gradient(circle at 22% 72%, rgba(241, 241, 241, 0.14), transparent 50%),
                  linear-gradient(135deg, #0b0b0b, #171414);
    }
    .frame-copy { position: relative; z-index: 2; max-width: 620px; }
    .reel-tag { font-family: 'IBM Plex Mono', monospace; font-size: 0.72rem; color: var(--rec); letter-spacing: 0.18em; margin-bottom: 0.7rem; display: block; }
    .anamorphic-frame h1, .anamorphic-frame h2 {
      font-family: 'Instrument Serif', serif; font-weight: 400;
      font-size: clamp(2.4rem, 5.8vw, 5.2rem); line-height: 0.96; margin-bottom: 0.8rem;
    }
    .anamorphic-frame p { color: var(--muted); line-height: 1.6; max-width: 48ch; }
  </style>
</head>
<body>
  <div class="cinema-hud">
    <span><i class="rec-dot"></i>REC · 35MM ANAMORPHIC</span>
    <span id="tc">00:00:00:00</span>
    <span>DIRECTOR'S ARCHIVE</span>
  </div>
  <main>
    <section class="scene-block">
      <article class="anamorphic-frame">
        <div class="frame-bg"></div>
        <div class="frame-copy">
          <span class="reel-tag">SCENE 01 // OPENING TITLE</span>
          <h1>Cinema Told Through <em>Silence & Light.</em></h1>
          <p>Widescreen 2.39:1 letterbox framing, live 24fps timecode telemetry, and unhurried GSAP clip-path scene reveals.</p>
        </div>
      </article>
    </section>
    <section class="scene-block">
      <article class="anamorphic-frame">
        <div class="frame-bg" style="background:radial-gradient(circle at 30% 40%, rgba(225,0,0,0.28), transparent 52%), linear-gradient(120deg, #0a0a0a, #19191b)"></div>
        <div class="frame-copy">
          <span class="reel-tag">SCENE 02 // NOCTURNE IN AMBER</span>
          <h2>Atmospheric <em>Storyboarding.</em></h2>
          <p>Every scroll chapter unfolds like a director's cut—paired with crisp monochrome typography and crimson film-slate accents.</p>
        </div>
      </article>
    </section>
  </main>
  <script src="https://cdn.jsdelivr.net/npm/lenis@1.1.18/dist/lenis.min.js"></script>
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.12.7/dist/gsap.min.js"></script>
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.12.7/dist/ScrollTrigger.min.js"></script>
  <script>
    const lenis = new Lenis({ duration: 1.3 });
    lenis.on('scroll', ScrollTrigger.update);
    gsap.ticker.add((t) => lenis.raf(t * 1000));
    gsap.ticker.lagSmoothing(0);

    gsap.registerPlugin(ScrollTrigger);
    document.querySelectorAll('.anamorphic-frame').forEach((frame) => {
      gsap.from(frame, {
        clipPath: 'inset(14% 0% 14% 0%)', opacity: 0.25, duration: 1.15, ease: 'power3.out',
        scrollTrigger: { trigger: frame, start: 'top 80%' }
      });
    });

    // Live 24fps film timecode HUD
    const tc = document.getElementById('tc');
    let frames = 0;
    setInterval(() => {
      frames++;
      const f = String(frames % 24).padStart(2, '0');
      const s = String(Math.floor(frames / 24) % 60).padStart(2, '0');
      const m = String(Math.floor(frames / 1440) % 60).padStart(2, '0');
      tc.textContent = `00:${m}:${s}:${f}`;
    }, 1000 / 24);
  </script>
</body>
</html>"""

    examples.append({
        "id": "aww_nabil_cinema",
        "category": "awwwards_cinematography",
        "palette": "nabil_cinema_red",
        "prompt": "Design a director and cinematographer storytelling portfolio inspired by nabilissa.com with cinema black (#080808), crisp white (#F1F1F1), 35mm Rec Red (#E10000), widescreen 2.39:1 anamorphic frames, live 24fps timecode HUD, and GSAP letterbox clip-path animations.",
        "response": (
            "### Art Direction — Nabil Studio (Filmic 2.39:1 Storytelling)\n"
            "- **Palette (35mm Cinema Noir):** `--bg: #080808`, `--ink: #F1F1F1`, `--rec: #E10000`, `--muted: #848484`\n"
            "- **Typography:** `Instrument Serif` cinematic titles + `IBM Plex Mono` live 24fps timecode HUD.\n"
            "- **GSAP + Lenis:** Letterbox `clip-path: inset(14% 0%)` widescreen opening transitions.\n\n"
            f"```html\n{nabil_html}\n```"
        ),
    })

    # 9. NEUTOMNI INSPIRED — Pinned 3D Stacking Card Deck + Signal Crimson Agency
    neut_html = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>NEUTRO STUDIO — Pinned Scroll-Scrubbed Card Deck</title>
  <link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@500&family=Space+Grotesk:wght@500;700&display=swap" rel="stylesheet" />
  <style>
    :root {
      --bg: #F6F6F6;
      --surface: #FFFFFF;
      --ink: #141414;
      --crimson: #CF1830;
      --muted: #666666;
      --border: rgba(20, 20, 20, 0.12);
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body { background: var(--bg); color: var(--ink); font-family: 'Space Grotesk', sans-serif; overflow-x: hidden; }
    .hero {
      min-height: 85vh; display: grid; align-content: center;
      padding: 4rem clamp(1.5rem, 6vw, 5rem); border-bottom: 1px solid var(--border);
    }
    .kicker { font-family: 'IBM Plex Mono', monospace; font-size: 0.78rem; color: var(--crimson); letter-spacing: 0.16em; margin-bottom: 1rem; }
    h1 { font-size: clamp(3rem, 8vw, 7.2rem); line-height: 0.92; letter-spacing: -0.04em; max-width: 14ch; }
    h1 span { color: var(--crimson); }
    .deck-section { padding: 4rem clamp(1.5rem, 6vw, 5rem) 10rem; max-width: 1120px; margin: 0 auto; }
    .stack-card {
      position: sticky; top: 10vh; margin-bottom: 4rem;
      min-height: 68vh; border-radius: 26px; padding: clamp(2rem, 4.5vw, 4rem);
      border: 1px solid var(--border); background: var(--surface);
      box-shadow: 0 28px 70px rgba(20, 20, 20, 0.08);
      display: grid; grid-template-columns: 1.1fr 0.9fr; gap: 2rem; align-items: center;
      transform-origin: top center;
    }
    @media (max-width: 780px) { .stack-card { grid-template-columns: 1fr; } }
    .stack-card.dark { background: #141414; color: #F6F6F6; }
    .stack-card.crimson { background: var(--crimson); color: #FFFFFF; }
    .stack-card h2 { font-size: clamp(2.1rem, 4vw, 3.5rem); line-height: 1.02; margin-bottom: 1rem; }
    .stack-card p { opacity: 0.8; line-height: 1.65; font-size: 1.05rem; }
    .card-art {
      height: 100%; min-height: 240px; border-radius: 18px;
      border: 1px solid currentColor; opacity: 0.85;
      display: grid; place-items: center; font-family: 'IBM Plex Mono', monospace; font-size: 0.85rem; letter-spacing: 0.14em;
    }
  </style>
</head>
<body>
  <section class="hero">
    <div class="kicker">DIGITAL DESIGN & MOTION STUDIO</div>
    <h1>Scroll Systems Built to <span>Stick.</span></h1>
  </section>
  <section class="deck-section">
    <article class="stack-card">
      <div><div class="kicker">01 / STRATEGY</div><h2>Kinetic Brand Flagships</h2><p>High-contrast Swiss alabaster surfaces paired with razor-sharp crimson accents and buttery Lenis inertia.</p></div>
      <div class="card-art">PLATE 01 // GRID ARCHITECTURE</div>
    </article>
    <article class="stack-card dark">
      <div><div class="kicker" style="color:#ff6b7d">02 / INTERACTION</div><h2>Depth-Scaled Card Stacks</h2><p>As each case study enters, GSAP ScrollTrigger scales and dims prior cards into layered 3D perspective.</p></div>
      <div class="card-art">PLATE 02 // SCROLL SCRUBBING</div>
    </article>
    <article class="stack-card crimson">
      <div><div class="kicker" style="color:#fff">03 / LAUNCH</div><h2>60fps Production Engineering</h2><p>Zero layout thrash, GPU-composited transforms, and tactile typography engineered for conversion.</p></div>
      <div class="card-art">PLATE 03 // PRODUCTION SHIP</div>
    </article>
  </section>
  <script src="https://cdn.jsdelivr.net/npm/lenis@1.1.18/dist/lenis.min.js"></script>
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.12.7/dist/gsap.min.js"></script>
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.12.7/dist/ScrollTrigger.min.js"></script>
  <script>
    const lenis = new Lenis({ duration: 1.15 });
    lenis.on('scroll', ScrollTrigger.update);
    gsap.ticker.add((t) => lenis.raf(t * 1000));
    gsap.ticker.lagSmoothing(0);

    gsap.registerPlugin(ScrollTrigger);
    gsap.from('.hero > *', { y: 45, opacity: 0, stagger: 0.12, duration: 0.95, ease: 'power4.out' });
    const cards = gsap.utils.toArray('.stack-card');
    cards.forEach((card, i) => {
      if (i === cards.length - 1) return;
      gsap.to(card, {
        scale: 0.91, opacity: 0.55,
        scrollTrigger: { trigger: cards[i + 1], start: 'top 80%', end: 'top 15%', scrub: true }
      });
    });
  </script>
</body>
</html>"""

    examples.append({
        "id": "aww_neutomni_scroll_deck",
        "category": "awwwards_scroll_motion",
        "palette": "neutomni_crimson_light",
        "prompt": "Build a modern digital design studio site inspired by neutomni.com using crisp light alabaster (#F6F6F6), signal crimson (#CF1830), and obsidian ink (#141414) with a GSAP ScrollTrigger depth-scaling sticky card stack and Lenis smooth scroll.",
        "response": (
            "### Art Direction — Neutro Studio (Neutomni-Inspired Scroll Deck)\n"
            "- **Palette (Alabaster & Signal Crimson):** `--bg: #F6F6F6`, `--crimson: #CF1830`, `--ink: #141414`, `--surface: #FFFFFF`\n"
            "- **GSAP + Lenis Choreography:** Sticky layered case-study deck where each incoming card scrubs the previous card's scale and depth.\n\n"
            f"```html\n{neut_html}\n```"
        ),
    })

    # 10. CHARLES LECLERC INSPIRED — Editorial Motorsport Monograph & Asymmetric Grid
    leclerc_html = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>MONACO 16 — Asymmetric Editorial Monograph</title>
  <link href="https://fonts.googleapis.com/css2?family=Bodoni+Moda:ital,opsz,wght@0,6..96,600;1,6..96,400&family=IBM+Plex+Mono:wght@400;500&family=Plus+Jakarta+Sans:wght@400;500&display=swap" rel="stylesheet" />
  <style>
    :root {
      --bg: #000016;
      --surface: #0A0A26;
      --ink: #F1F1F1;
      --steel: #9797A5;
      --scarlet: #D91E2A;
      --border: rgba(151, 151, 165, 0.22);
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body { background: var(--bg); color: var(--ink); font-family: 'Plus Jakarta Sans', sans-serif; overflow-x: hidden; }
    .mono-grid {
      display: grid; grid-template-columns: 280px 1fr; min-height: 100vh;
    }
    @media (max-width: 860px) { .mono-grid { grid-template-columns: 1fr; } .rail { position: static !important; height: auto !important; } }
    .rail {
      position: sticky; top: 0; height: 100vh; padding: 2.5rem 2rem;
      border-right: 1px solid var(--border);
      display: flex; flex-direction: column; justify-content: space-between;
    }
    .rail-num { font-family: 'Bodoni Moda', serif; font-size: 5rem; line-height: 0.85; color: var(--scarlet); }
    .rail-meta { font-family: 'IBM Plex Mono', monospace; font-size: 0.74rem; color: var(--steel); letter-spacing: 0.14em; line-height: 1.9; text-transform: uppercase; }
    .content { padding: clamp(2rem, 6vw, 5.5rem); display: grid; gap: 5rem; }
    .spread { display: grid; grid-template-columns: 1.2fr 0.8fr; gap: 2.5rem; align-items: end; padding-bottom: 4rem; border-bottom: 1px solid var(--border); }
    @media (max-width: 780px) { .spread { grid-template-columns: 1fr; } }
    .spread h1, .spread h2 { font-family: 'Bodoni Moda', serif; font-size: clamp(2.8rem, 6vw, 5.4rem); line-height: 0.94; font-weight: 600; }
    .spread h1 em { color: var(--scarlet); font-style: italic; font-weight: 400; }
    .spread p { color: var(--steel); line-height: 1.75; }
    .editorial-plate {
      aspect-ratio: 4 / 5; border-radius: 14px; border: 1px solid var(--border);
      background: linear-gradient(155deg, #0d0d2e, #000016 65%, rgba(217, 30, 42, 0.35));
      display: flex; align-items: flex-end; padding: 1.5rem;
      font-family: 'IBM Plex Mono', monospace; font-size: 0.74rem; color: var(--steel); letter-spacing: 0.14em;
    }
  </style>
</head>
<body>
  <div class="mono-grid">
    <aside class="rail">
      <div><div class="rail-num">16</div><div class="rail-meta">MONACO · MARANELLO</div></div>
      <div class="rail-meta">MIDNIGHT NAVY #000016<br />STEEL #9797A5<br />SCARLET #D91E2A</div>
    </aside>
    <main class="content">
      <section class="spread">
        <div>
          <h1>Precision &<br /><em>Grace</em> at 320 km/h.</h1>
          <p style="margin-top:1.5rem">An asymmetric luxury monograph pairing a pinned telemetry sidebar with wide Bodoni Moda editorial spreads and restrained scarlet highlights.</p>
        </div>
        <div class="editorial-plate">ARCHIVE 01 // QUALIFYING LAP</div>
      </section>
      <section class="spread">
        <div class="editorial-plate" style="aspect-ratio:16/10">ARCHIVE 02 // HELMET MONOGRAPH</div>
        <div>
          <h2>Built Like a<br />Print Issue.</h2>
          <p style="margin-top:1rem">Generous negative space, hairline steel borders, and Lenis + GSAP clip-path plate reveals create unmistakable magazine poise.</p>
        </div>
      </section>
    </main>
  </div>
  <script src="https://cdn.jsdelivr.net/npm/lenis@1.1.18/dist/lenis.min.js"></script>
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.12.7/dist/gsap.min.js"></script>
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.12.7/dist/ScrollTrigger.min.js"></script>
  <script>
    const lenis = new Lenis({ duration: 1.2 });
    lenis.on('scroll', ScrollTrigger.update);
    gsap.ticker.add((t) => lenis.raf(t * 1000));
    gsap.ticker.lagSmoothing(0);

    gsap.registerPlugin(ScrollTrigger);
    gsap.utils.toArray('.editorial-plate').forEach((plate) => {
      gsap.from(plate, {
        clipPath: 'inset(0% 0% 100% 0%)', duration: 1.1, ease: 'power4.out',
        scrollTrigger: { trigger: plate, start: 'top 85%' }
      });
    });
  </script>
</body>
</html>"""

    examples.append({
        "id": "aww_leclerc_monograph",
        "category": "awwwards_editorial_layout",
        "palette": "leclerc_midnight_steel",
        "prompt": "Create a luxury editorial monograph website inspired by charlesleclerc.com using midnight navy (#000016), steel silver (#9797A5), crisp white, and racing scarlet (#D91E2A), with a pinned left telemetry rail, asymmetric magazine spreads, and GSAP clip-path reveals.",
        "response": (
            "### Art Direction — Monaco 16 (Charles Leclerc-Inspired Monograph)\n"
            "- **Palette (Midnight Navy & Steel):** `--bg: #000016`, `--steel: #9797A5`, `--scarlet: #D91E2A`, `--ink: #F1F1F1`\n"
            "- **Layout:** Asymmetric 2-column magazine grid with a sticky left numeral/telemetry rail and `Bodoni Moda` editorial spreads.\n\n"
            f"```html\n{leclerc_html}\n```"
        ),
    })

    # 11. LOOPSII INSPIRED — Warm Charcoal & Pistachio Lime Modular Bento Layout
    loopsii_html = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>CADENCE — Modular Bento Layout & Tactile Micro-Motion</title>
  <link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@500&family=Plus+Jakarta+Sans:wght@400;600;700&display=swap" rel="stylesheet" />
  <style>
    :root {
      --bg: #F3F3EE;
      --ink: #1C1C1A;
      --lime: #E2F298;
      --surface: #FFFFFF;
      --muted: #73736E;
      --border: rgba(28, 28, 26, 0.12);
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body { background: var(--bg); color: var(--ink); font-family: 'Plus Jakarta Sans', sans-serif; padding: clamp(1.5rem, 4vw, 3.5rem); max-width: 1240px; margin: 0 auto; }
    .top { display: flex; justify-content: space-between; align-items: center; margin-bottom: 3rem; }
    .logo { font-weight: 700; font-size: 1.15rem; letter-spacing: -0.02em; }
    .pill { padding: 0.6rem 1.2rem; border-radius: 999px; background: var(--ink); color: var(--lime); font-size: 0.82rem; font-weight: 600; border: none; cursor: pointer; }
    h1 { font-size: clamp(2.8rem, 6.4vw, 5.4rem); line-height: 0.96; letter-spacing: -0.04em; max-width: 14ch; margin-bottom: 2.5rem; }
    .bento {
      display: grid; grid-template-columns: repeat(12, 1fr); gap: 1.15rem;
    }
    .tile {
      border-radius: 24px; padding: 2rem; border: 1px solid var(--border);
      background: var(--surface); display: flex; flex-direction: column; justify-content: space-between; min-height: 240px;
      transition: transform 0.3s cubic-bezier(0.22, 1, 0.36, 1);
    }
    .tile:hover { transform: translateY(-5px); }
    .span-7 { grid-column: span 7; }
    .span-5 { grid-column: span 5; }
    .span-4 { grid-column: span 4; }
    .span-8 { grid-column: span 8; }
    @media (max-width: 820px) { .span-7, .span-5, .span-4, .span-8 { grid-column: span 12; } }
    .tile.dark { background: var(--ink); color: #F3F3EE; }
    .tile.lime { background: var(--lime); color: var(--ink); }
    .tag { font-family: 'IBM Plex Mono', monospace; font-size: 0.72rem; letter-spacing: 0.12em; text-transform: uppercase; opacity: 0.68; }
    .tile h3 { font-size: 1.7rem; letter-spacing: -0.02em; margin: 0.75rem 0 0.5rem; }
    .tile p { opacity: 0.78; line-height: 1.55; }
    .big-num { font-size: 3.4rem; font-weight: 700; letter-spacing: -0.04em; }
  </style>
</head>
<body>
  <header class="top"><div class="logo">Cadence.</div><button class="pill">Start Free Studio</button></header>
  <h1>Everything independent studios need, in one calm grid.</h1>
  <section class="bento">
    <article class="tile span-7 dark">
      <span class="tag">LIVE CASHFLOW</span>
      <div><div class="big-num">$48,920</div><p>Automated milestone invoicing with zero spreadsheet friction.</p></div>
    </article>
    <article class="tile span-5 lime">
      <span class="tag">CLIENT PORTAL</span>
      <div><h3>One-Click Approvals</h3><p>Share prototypes, contracts, and timelines in a single tactile workspace.</p></div>
    </article>
    <article class="tile span-4">
      <span class="tag">TIME TRACKING</span>
      <div><h3>Focus Sprints</h3><p>Ambient timers that auto-attach directly to client retainers.</p></div>
    </article>
    <article class="tile span-8">
      <span class="tag">MODULAR WORKFLOW</span>
      <div><h3>Designed for Clarity, Not Clutter</h3><p>Warm neutral surfaces, crisp 24px bento radii, and pistachio-lime accents highlight only what matters next.</p></div>
    </article>
  </section>
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.12.7/dist/gsap.min.js"></script>
  <script>
    gsap.from('h1', { y: 36, opacity: 0, duration: 0.9, ease: 'power4.out' });
    gsap.from('.tile', { y: 42, opacity: 0, stagger: 0.1, duration: 0.85, delay: 0.2, ease: 'power3.out' });
  </script>
</body>
</html>"""

    examples.append({
        "id": "aww_loopsii_bento",
        "category": "awwwards_modular_layout",
        "palette": "loopsii_charcoal_lime",
        "prompt": "Design a clean modern freelancer workspace landing page inspired by loopsii.com using warm charcoal (#1C1C1A), pistachio lime (#E2F298), and warm off-white (#F3F3EE) with an asymmetric 12-column bento grid layout and crisp GSAP staggered tile animations.",
        "response": (
            "### Art Direction — Cadence (Loopsii-Inspired Bento Layout)\n"
            "- **Palette (Warm Charcoal & Pistachio Lime):** `--bg: #F3F3EE`, `--ink: #1C1C1A`, `--lime: #E2F298`, `--surface: #FFFFFF`\n"
            "- **Layout:** 12-column asymmetric bento grid (`7/5` + `4/8`) with tactile hover lift and `power3.out` GSAP tile stagger.\n\n"
            f"```html\n{loopsii_html}\n```"
        ),
    })

    # 12. E-CELL RVU INSPIRED — Warm Ivory, Founder Amber & Sky Cyan Startup Summit
    ecell_html = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>VENTURE SUMMIT — Founder Amber & 3D Prism Stage</title>
  <link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@500&family=Plus+Jakarta+Sans:wght@400;600;700&family=Syne:wght@700;800&display=swap" rel="stylesheet" />
  <style>
    :root {
      --bg: #FFFAF0;
      --surface: #FFF1D6;
      --ink: #171614;
      --amber: #F6B94E;
      --sky: #0284C7;
      --muted: #665E52;
      --border: rgba(23, 22, 20, 0.14);
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body { background: var(--bg); color: var(--ink); font-family: 'Plus Jakarta Sans', sans-serif; overflow-x: hidden; }
    .hero {
      min-height: 92vh; display: grid; grid-template-columns: 1.15fr 0.85fr; align-items: center; gap: 2rem;
      padding: 4rem clamp(1.5rem, 6vw, 5rem); max-width: 1300px; margin: 0 auto;
    }
    @media (max-width: 860px) { .hero { grid-template-columns: 1fr; } }
    .badge {
      display: inline-block; padding: 0.45rem 1rem; border-radius: 999px;
      background: var(--surface); border: 1px solid var(--border);
      font-family: 'JetBrains Mono', monospace; font-size: 0.74rem; letter-spacing: 0.12em; color: var(--sky); margin-bottom: 1.3rem;
    }
    h1 { font-family: 'Syne', sans-serif; font-size: clamp(2.8rem, 6.2vw, 5.5rem); line-height: 0.94; letter-spacing: -0.03em; margin-bottom: 1.3rem; }
    h1 span { background: linear-gradient(120deg, var(--amber), #f59e0b); padding: 0 0.25em; border-radius: 10px; }
    .lead { color: var(--muted); font-size: 1.08rem; line-height: 1.65; max-width: 48ch; margin-bottom: 2rem; }
    .stats { display: flex; gap: 2.5rem; flex-wrap: wrap; padding-top: 1.5rem; border-top: 1px solid var(--border); }
    .stats strong { display: block; font-family: 'Syne', sans-serif; font-size: 2.2rem; }
    .stats span { font-family: 'JetBrains Mono', monospace; font-size: 0.72rem; color: var(--muted); text-transform: uppercase; }
    #prism-canvas { width: 100%; height: 460px; display: block; border-radius: 26px; background: radial-gradient(circle at 50% 45%, var(--surface), var(--bg)); border: 1px solid var(--border); }
  </style>
  <script type="importmap">
    { "imports": { "three": "https://unpkg.com/three@0.170.0/build/three.module.js" } }
  </script>
</head>
<body>
  <section class="hero">
    <div>
      <div class="badge">ENTREPRENEURSHIP CELL · ANNUAL SUMMIT</div>
      <h1>BUILD WHAT<br /><span>MATTERS</span> NEXT.</h1>
      <p class="lead">Warm ivory surfaces, founder amber highlights, and an interactive Three.js golden prism stage built for student founders and venture builders.</p>
      <div class="stats">
        <div><strong class="counter" data-target="120">0</strong><span>Startups Pitching</span></div>
        <div><strong class="counter" data-target="45">0</strong><span>VC Mentors</span></div>
        <div><strong class="counter" data-target="2500">0</strong><span>Builders</span></div>
      </div>
    </div>
    <canvas id="prism-canvas"></canvas>
  </section>
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.12.7/dist/gsap.min.js"></script>
  <script type="module">
    import * as THREE from 'three';

    const canvas = document.getElementById('prism-canvas');
    const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.setSize(canvas.clientWidth, canvas.clientHeight);

    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(42, canvas.clientWidth / canvas.clientHeight, 0.1, 100);
    camera.position.z = 5.4;

    scene.add(new THREE.AmbientLight(0xffffff, 0.9));
    const key = new THREE.DirectionalLight(0xf6b94e, 2.8);
    key.position.set(4, 5, 5);
    const sky = new THREE.PointLight(0x38bdf8, 3.2, 16);
    sky.position.set(-4, -2, 4);
    scene.add(key, sky);

    const prism = new THREE.Mesh(
      new THREE.OctahedronGeometry(1.55, 0),
      new THREE.MeshPhysicalMaterial({ color: 0xf6b94e, metalness: 0.45, roughness: 0.16, clearcoat: 1.0 })
    );
    const orbit = new THREE.Mesh(
      new THREE.TorusGeometry(2.15, 0.03, 18, 96),
      new THREE.MeshStandardMaterial({ color: 0x0284c7, metalness: 0.7, roughness: 0.2 })
    );
    orbit.rotation.x = Math.PI * 0.36;
    scene.add(prism, orbit);

    gsap.from('.hero > div > *', { y: 36, opacity: 0, stagger: 0.1, duration: 0.9, ease: 'power3.out' });
    document.querySelectorAll('.counter').forEach((el) => {
      const obj = { val: 0 };
      gsap.to(obj, {
        val: Number(el.dataset.target), duration: 1.6, ease: 'power2.out',
        onUpdate: () => (el.textContent = Math.round(obj.val).toLocaleString() + '+')
      });
    });

    const clock = new THREE.Clock();
    function tick() {
      requestAnimationFrame(tick);
      const t = clock.getElapsedTime();
      prism.rotation.y = t * 0.45;
      prism.rotation.x = Math.sin(t * 0.6) * 0.25;
      orbit.rotation.z = -t * 0.35;
      renderer.render(scene, camera);
    }
    tick();
  </script>
</body>
</html>"""

    examples.append({
        "id": "aww_ecell_summit",
        "category": "awwwards_summit_3d",
        "palette": "ecell_ivory_amber",
        "prompt": "Build an entrepreneurship summit website inspired by ecell-rvu.vercel.app using warm ivory (#FFFAF0), founder amber (#F6B94E), and sky cyan (#0284C7) with an interactive Three.js golden prism hero and animated GSAP stat counters.",
        "response": (
            "### Art Direction — Venture Summit (E-Cell RVU-Inspired)\n"
            "- **Palette (Warm Ivory & Founder Amber):** `--bg: #FFFAF0`, `--surface: #FFF1D6`, `--amber: #F6B94E`, `--sky: #0284C7`, `--ink: #171614`\n"
            "- **3D Hero + Motion:** Interactive Three.js amber octahedron prism + orbiting sky-cyan ring + GSAP numeric counters.\n\n"
            f"```html\n{ecell_html}\n```"
        ),
    })

    return examples
