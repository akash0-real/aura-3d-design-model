"""Unique, held-out validation templates (ZERO overlap with train.jsonl).
Each validation sample tests a distinct real-world web craft technique:
1. Scroll-over sticky curtain sections + Lenis smooth scroll
2. Interactive 3D WebGL shader + hover-triggered color theme shift
3. Asymmetric editorial grid + GSAP Split-line kinetic typography
4. Interactive 3D product stage + ScrollTrigger pinned chapter showcase
"""


def build_unique_validation_templates() -> list[dict]:
    val_examples = []

    # VAL 1: Scroll-Over Overlapping Curtain Sections (Inspired by modern agency scroll-over mechanics)
    v1_html = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>STRATA — Scroll-Over Curtain Architecture</title>
  <link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=Syne:wght@700;800&family=Plus+Jakarta+Sans:wght@400;500&display=swap" rel="stylesheet" />
  <style>
    :root {
      --bg-1: #0D0F12;
      --bg-2: #F4EFE6;
      --bg-3: #1B3A2F;
      --ink-light: #F7F4EE;
      --ink-dark: #111315;
      --accent: #E85D3F;
      --border-light: rgba(247, 244, 238, 0.16);
      --border-dark: rgba(17, 19, 21, 0.14);
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body { background: var(--bg-1); color: var(--ink-light); font-family: 'Plus Jakarta Sans', sans-serif; overflow-x: hidden; }
    header {
      position: fixed; top: 0; left: 0; right: 0; z-index: 40;
      display: flex; justify-content: space-between; align-items: center;
      padding: 1.25rem clamp(1.5rem, 5vw, 4rem);
      mix-blend-mode: difference; color: #FFFFFF;
      font-family: 'IBM Plex Mono', monospace; font-size: 0.76rem; letter-spacing: 0.16em;
    }
    main { position: relative; }
    .layer {
      position: sticky; top: 0; min-height: 100vh;
      display: grid; align-content: center;
      padding: 6rem clamp(1.5rem, 7vw, 6rem);
      box-shadow: 0 -24px 60px rgba(0, 0, 0, 0.35);
    }
    .layer-1 { background: var(--bg-1); color: var(--ink-light); z-index: 1; }
    .layer-2 { background: var(--bg-2); color: var(--ink-dark); z-index: 2; border-top: 1px solid var(--border-dark); }
    .layer-3 { background: var(--bg-3); color: var(--ink-light); z-index: 3; border-top: 1px solid var(--border-light); }
    .eyebrow {
      font-family: 'IBM Plex Mono', monospace; font-size: 0.74rem;
      letter-spacing: 0.18em; text-transform: uppercase; color: var(--accent);
      margin-bottom: 1.2rem; display: block;
    }
    .layer h1, .layer h2 {
      font-family: 'Syne', sans-serif;
      font-size: clamp(2.8rem, 7.2vw, 6.4rem);
      line-height: 0.94; letter-spacing: -0.035em; max-width: 14ch; margin-bottom: 1.4rem;
    }
    .layer p { max-width: 52ch; line-height: 1.7; font-size: 1.06rem; opacity: 0.82; }
    footer {
      position: relative; z-index: 4; background: #090A0C; color: var(--ink-light);
      padding: 3rem clamp(1.5rem, 7vw, 6rem);
      display: flex; justify-content: space-between; font-family: 'IBM Plex Mono', monospace; font-size: 0.74rem;
    }
  </style>
</head>
<body>
  <header><span>STRATA STUDIO</span><span>SCROLL-OVER LAYERS · 60FPS</span></header>
  <main>
    <section class="layer layer-1">
      <span class="eyebrow">01 // DEPTH CURTAIN</span>
      <h1>Scroll-Over Editorial Layers.</h1>
      <p>Each full-viewport chapter glides cleanly over the previous surface while GSAP scales and dims the receding layer for physical depth.</p>
    </section>
    <section class="layer layer-2">
      <span class="eyebrow">02 // LIMESTONE CONTRAST</span>
      <h2>Tactile Light Transitions.</h2>
      <p>High-contrast warm limestone replaces dark basalt mid-scroll while the navigation uses CSS mix-blend-mode difference to stay legible automatically.</p>
    </section>
    <section class="layer layer-3">
      <span class="eyebrow">03 // FOREST EMERALD</span>
      <h2>Disciplined Motion Grammar.</h2>
      <p>Built with Lenis smooth wheel inertia synchronized directly to GSAP ScrollTrigger for jitter-free scroll-over transitions.</p>
    </section>
  </main>
  <footer><span>STRATA ARCHIVE</span><span>2026</span></footer>
  <script src="https://cdn.jsdelivr.net/npm/lenis@1.1.18/dist/lenis.min.js"></script>
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.12.7/dist/gsap.min.js"></script>
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.12.7/dist/ScrollTrigger.min.js"></script>
  <script>
    const lenis = new Lenis({ duration: 1.2 });
    lenis.on('scroll', ScrollTrigger.update);
    gsap.ticker.add((t) => lenis.raf(t * 1000));
    gsap.ticker.lagSmoothing(0);

    gsap.registerPlugin(ScrollTrigger);
    const layers = gsap.utils.toArray('.layer');
    layers.forEach((layer, idx) => {
      if (idx === layers.length - 1) return;
      gsap.to(layer, {
        scale: 0.93,
        opacity: 0.45,
        scrollTrigger: {
          trigger: layers[idx + 1],
          start: 'top bottom',
          end: 'top top',
          scrub: true
        }
      });
    });
  </script>
</body>
</html>"""

    val_examples.append({
        "id": "val_scroll_over_curtains",
        "source_url": "validation_held_out",
        "category": "scroll_over_architecture",
        "palette": "strata_curtain",
        "prompt": "Build a scroll-over editorial website where each full-screen section slides over the previous one with depth scaling, mix-blend-mode navigation, warm limestone and emerald color shifts, and Lenis + GSAP ScrollTrigger.",
        "response": (
            "### Art Direction — Strata Scroll-Over Architecture\n"
            "- **Palette:** `#0D0F12` (Basalt) → `#F4EFE6` (Limestone) → `#1B3A2F` (Deep Forest) with `#E85D3F` Vermilion Accent\n"
            "- **Motion:** Sticky scroll-over sections where GSAP scrubs the receding section's scale (`0.93`) and opacity (`0.45`) synced with Lenis.\n\n"
            f"```html\n{v1_html}\n```"
        ),
    })

    # VAL 2: Interactive 3D Three.js Terrain Ribbon + ScrollTrigger Camera Flyover
    v2_html = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>TOPOGRAPH — 3D Procedural Terrain & Scroll Flyover</title>
  <link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,600;1,400&family=JetBrains+Mono:wght@400;500&family=Plus+Jakarta+Sans:wght@400;500&display=swap" rel="stylesheet" />
  <style>
    :root {
      --bg: #0C0A09;
      --surface: #1A1512;
      --ink: #F5EDE2;
      --ochre: #DF8633;
      --teal: #49A6A2;
      --muted: #A19385;
      --border: rgba(223, 134, 51, 0.22);
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body { background: var(--bg); color: var(--ink); font-family: 'Plus Jakarta Sans', sans-serif; overflow-x: hidden; }
    #terrain { position: fixed; inset: 0; width: 100vw; height: 100vh; z-index: 0; pointer-events: none; }
    header {
      position: fixed; top: 0; left: 0; right: 0; z-index: 30;
      display: flex; justify-content: space-between; padding: 1.4rem clamp(1.5rem, 5vw, 4rem);
      font-family: 'JetBrains Mono', monospace; font-size: 0.74rem; letter-spacing: 0.14em;
      border-bottom: 1px solid var(--border); background: rgba(12, 10, 9, 0.7); backdrop-filter: blur(10px);
    }
    main { position: relative; z-index: 10; }
    section.beat {
      min-height: 100vh; display: flex; align-items: center;
      padding: 6rem clamp(1.5rem, 7vw, 6rem);
    }
    .panel {
      max-width: 500px; padding: 2.2rem; border-radius: 18px;
      border: 1px solid var(--border); background: rgba(26, 21, 18, 0.78); backdrop-filter: blur(16px);
    }
    .tag { font-family: 'JetBrains Mono', monospace; font-size: 0.72rem; color: var(--ochre); letter-spacing: 0.16em; margin-bottom: 0.8rem; display: block; }
    h1, h2 { font-family: 'Cormorant Garamond', serif; font-size: clamp(2.6rem, 5.2vw, 4.4rem); line-height: 0.96; margin-bottom: 1rem; }
    h1 em { color: var(--teal); font-style: italic; }
    p { color: var(--muted); line-height: 1.7; }
  </style>
  <script type="importmap">
    { "imports": { "three": "https://unpkg.com/three@0.170.0/build/three.module.js" } }
  </script>
</head>
<body>
  <canvas id="terrain"></canvas>
  <header><span>TOPOGRAPH // EXPEDITION</span><span>ELEVATION 4,200M</span></header>
  <main>
    <section class="beat">
      <div class="panel">
        <span class="tag">WAYPOINT 01 // RIDGE LINE</span>
        <h1>Cartography in <em>Real Time.</em></h1>
        <p>Scroll guides the Three.js camera across a procedural topographic ridge lit by warm ochre sunset and glacial teal fill.</p>
      </div>
    </section>
    <section class="beat" style="justify-content:flex-end">
      <div class="panel">
        <span class="tag">WAYPOINT 02 // THERMAL BASIN</span>
        <h2>Dynamic Elevation Shading.</h2>
        <p>Vertex-displaced terrain contours respond smoothly to GSAP ScrollTrigger camera pitch and altitude transitions.</p>
      </div>
    </section>
  </main>
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.12.7/dist/gsap.min.js"></script>
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.12.7/dist/ScrollTrigger.min.js"></script>
  <script type="module">
    import * as THREE from 'three';

    const canvas = document.getElementById('terrain');
    const renderer = new THREE.WebGLRenderer({ canvas, antialias: true });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.setSize(window.innerWidth, window.innerHeight);

    const scene = new THREE.Scene();
    scene.background = new THREE.Color(0x0c0a09);
    scene.fog = new THREE.FogExp2(0x0c0a09, 0.085);

    const camera = new THREE.PerspectiveCamera(48, window.innerWidth / window.innerHeight, 0.1, 100);
    camera.position.set(0, 3.4, 7.5);

    scene.add(new THREE.AmbientLight(0xffffff, 0.45));
    const sun = new THREE.DirectionalLight(0xdf8633, 2.6);
    sun.position.set(5, 6, 4);
    const fill = new THREE.PointLight(0x49a6a2, 3.8, 22);
    fill.position.set(-5, 2, 3);
    scene.add(sun, fill);

    const geo = new THREE.PlaneGeometry(22, 22, 72, 72);
    geo.rotateX(-Math.PI / 2);
    const pos = geo.attributes.position;
    for (let i = 0; i < pos.count; i++) {
      const x = pos.getX(i), z = pos.getZ(i);
      const y = Math.sin(x * 0.45) * Math.cos(z * 0.45) * 1.15 + Math.sin((x + z) * 0.8) * 0.35;
      pos.setY(i, y);
    }
    geo.computeVertexNormals();

    const mesh = new THREE.Mesh(
      geo,
      new THREE.MeshStandardMaterial({ color: 0x261d17, roughness: 0.65, metalness: 0.25, flatShading: true })
    );
    const wire = new THREE.Mesh(
      geo,
      new THREE.MeshBasicMaterial({ color: 0xdf8633, wireframe: true, transparent: true, opacity: 0.28 })
    );
    wire.position.y = 0.02;
    scene.add(mesh, wire);

    gsap.registerPlugin(ScrollTrigger);
    gsap.to(camera.position, {
      x: 2.2, y: 1.9, z: 3.8,
      scrollTrigger: { trigger: 'main', start: 'top top', end: 'bottom bottom', scrub: 1.3 }
    });

    const clock = new THREE.Clock();
    function animate() {
      requestAnimationFrame(animate);
      const t = clock.getElapsedTime();
      mesh.rotation.y = t * 0.04;
      wire.rotation.y = t * 0.04;
      camera.lookAt(0, 0, 0);
      renderer.render(scene, camera);
    }
    animate();

    window.addEventListener('resize', () => {
      camera.aspect = window.innerWidth / window.innerHeight;
      camera.updateProjectionMatrix();
      renderer.setSize(window.innerWidth, window.innerHeight);
    });
  </script>
</body>
</html>"""

    val_examples.append({
        "id": "val_3d_terrain_flyover",
        "source_url": "validation_held_out",
        "category": "3d_terrain_story",
        "palette": "topograph_ochre_teal",
        "prompt": "Create a 3D topographic expedition storytelling website using Three.js procedural terrain geometry with warm ochre and teal lighting, paired with a GSAP ScrollTrigger camera flyover.",
        "response": (
            "### Art Direction — Topograph 3D Flyover\n"
            "- **Palette:** `--bg: #0C0A09`, `--surface: #1A1512`, `--ochre: #DF8633`, `--teal: #49A6A2`\n"
            "- **3D Scene:** Procedural Three.js flat-shaded terrain + wireframe contour overlay with GSAP scrubbed camera altitude flight.\n\n"
            f"```html\n{v2_html}\n```"
        ),
    })

    # VAL 3: Interactive Hover-Reveal Editorial Index (Zero Three.js, Pure CSS Grid + GSAP)
    v3_html = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>INDEX 09 — Swiss Editorial Archive & Kinetic Hover</title>
  <link href="https://fonts.googleapis.com/css2?family=Bodoni+Moda:ital,opsz,wght@0,6..96,600;1,6..96,400&family=IBM+Plex+Mono:wght@400;500&family=Space+Grotesk:wght@400;600&display=swap" rel="stylesheet" />
  <style>
    :root {
      --bg: #F5F2EB;
      --ink: #121211;
      --accent: #C93B2B;
      --muted: #66635B;
      --border: rgba(18, 18, 17, 0.16);
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body { background: var(--bg); color: var(--ink); font-family: 'Space Grotesk', sans-serif; padding: clamp(1.5rem, 5vw, 4rem); }
    header {
      display: flex; justify-content: space-between; padding-bottom: 1.5rem;
      border-bottom: 1px solid var(--border);
      font-family: 'IBM Plex Mono', monospace; font-size: 0.74rem; letter-spacing: 0.14em;
    }
    main { max-width: 1180px; margin: 4rem auto; }
    h1 { font-family: 'Bodoni Moda', serif; font-size: clamp(3rem, 7.5vw, 6.6rem); line-height: 0.92; margin-bottom: 3rem; }
    h1 em { color: var(--accent); font-style: italic; font-weight: 400; }
    .archive-row {
      display: grid; grid-template-columns: 80px 1fr 220px; gap: 1.5rem; align-items: center;
      padding: 1.6rem 0; border-top: 1px solid var(--border); cursor: pointer;
    }
    .archive-row:last-child { border-bottom: 1px solid var(--border); }
    .num { font-family: 'IBM Plex Mono', monospace; color: var(--muted); font-size: 0.8rem; }
    .title { font-family: 'Bodoni Moda', serif; font-size: clamp(1.7rem, 3.2vw, 2.7rem); }
    .meta { font-family: 'IBM Plex Mono', monospace; font-size: 0.76rem; color: var(--accent); text-align: right; }
    @media (max-width: 720px) { .archive-row { grid-template-columns: 44px 1fr; } .meta { display: none; } }
  </style>
</head>
<body>
  <header><span>INDEX 09 // ARCHIVE</span><span>ZURICH · TOKYO</span></header>
  <main>
    <section>
      <h1>Curated <em>Works</em><br />in Motion.</h1>
      <div class="archive-row"><span class="num">001</span><span class="title">Kinetic Concrete Pavilion</span><span class="meta">ARCHITECTURE / 2026</span></div>
      <div class="archive-row"><span class="num">002</span><span class="title">Vermilion Print Monograph</span><span class="meta">EDITORIAL / 2026</span></div>
      <div class="archive-row"><span class="num">003</span><span class="title">Nocturne Audio Identity</span><span class="meta">BRAND SYSTEM / 2025</span></div>
    </section>
  </main>
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.12.7/dist/gsap.min.js"></script>
  <script>
    gsap.from('h1, .archive-row', { y: 36, opacity: 0, stagger: 0.1, duration: 0.85, ease: 'power4.out' });
    document.querySelectorAll('.archive-row').forEach((row) => {
      row.addEventListener('pointerenter', () => gsap.to(row, { x: 14, duration: 0.3, ease: 'power2.out' }));
      row.addEventListener('pointerleave', () => gsap.to(row, { x: 0, duration: 0.35, ease: 'power2.out' }));
    });
  </script>
</body>
</html>"""

    val_examples.append({
        "id": "val_swiss_editorial_index",
        "source_url": "validation_held_out",
        "category": "editorial_archive",
        "palette": "index_alabaster_vermilion",
        "prompt": "Design a minimal Swiss light-mode editorial archive page using warm paper (#F5F2EB), pitch ink (#121211), and vermilion (#C93B2B) with Bodoni Moda typography and tactile GSAP row hover choreography.",
        "response": (
            "### Art Direction — Index 09 Swiss Archive\n"
            "- **Palette:** `--bg: #F5F2EB`, `--ink: #121211`, `--accent: #C93B2B`, `--muted: #66635B`\n"
            "- **Motion:** `power4.out` staggered entrance + crisp horizontal GSAP row shift on hover.\n\n"
            f"```html\n{v3_html}\n```"
        ),
    })

    return val_examples
