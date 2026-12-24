"""Interactive 3D Product Configurator & Art-Directed Design System templates."""

from palettes import PALETTES


def build_3d_configurator(spec: dict) -> dict:
    """Interactive Three.js 3D object showcase with live material/finish swatches + GSAP camera focus."""
    p = PALETTES[spec["palette"]]
    swatches_js = ",\n      ".join(
        f"{{ name: '{s['name']}', color: '{s['color']}', metalness: {s['metalness']}, roughness: {s['roughness']}, cam: [{s['cam'][0]}, {s['cam'][1]}, {s['cam'][2]}] }}"
        for s in spec["swatches"]
    )
    swatches_html = "\n".join(
        f"""        <button class="swatch {'active' if i == 0 else ''}" data-idx="{i}">
          <span class="dot" style="background:{s['color']}"></span>
          <span>{s['name']}</span>
        </button>"""
        for i, s in enumerate(spec["swatches"])
    )

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{spec['brand']} — Interactive 3D Material Studio</title>
  <link href="{p['fonts_url']}" rel="stylesheet" />
  <style>
    :root {{
      --bg: {p['bg']};
      --surface: {p['surface']};
      --ink: {p['ink']};
      --muted: {p['muted']};
      --accent: {p['accent']};
      --accent-2: {p['accent_2']};
      --border: {p['border']};
      --font-display: '{p['display_font']}', sans-serif;
      --font-body: '{p['body_font']}', sans-serif;
      --font-mono: '{p['mono_font']}', monospace;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      background: var(--bg);
      color: var(--ink);
      font-family: var(--font-body);
      min-height: 100vh;
      overflow: hidden;
    }}
    .studio {{
      display: grid;
      grid-template-columns: 1.25fr 0.75fr;
      height: 100vh;
    }}
    @media (max-width: 860px) {{
      body {{ overflow: auto; }}
      .studio {{ grid-template-columns: 1fr; height: auto; }}
      .stage-wrap {{ height: 60vh; }}
    }}
    .stage-wrap {{
      position: relative;
      background: radial-gradient(circle at 50% 45%, color-mix(in srgb, var(--accent) 18%, var(--surface)), var(--bg));
    }}
    #stage {{ width: 100%; height: 100%; display: block; }}
    .stage-label {{
      position: absolute;
      left: 2rem; bottom: 2rem;
      font-family: var(--font-mono);
      font-size: 0.74rem;
      letter-spacing: 0.14em;
      text-transform: uppercase;
      color: var(--muted);
    }}
    .controls {{
      padding: clamp(2rem, 4vw, 3.5rem);
      border-left: 1px solid var(--border);
      background: var(--surface);
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      gap: 2rem;
    }}
    .kicker {{
      font-family: var(--font-mono);
      font-size: 0.75rem;
      letter-spacing: 0.16em;
      text-transform: uppercase;
      color: var(--accent);
      margin-bottom: 0.85rem;
    }}
    h1 {{
      font-family: var(--font-display);
      font-size: clamp(2.1rem, 3.4vw, 3.2rem);
      line-height: 1.02;
      margin-bottom: 1rem;
    }}
    .desc {{
      color: var(--muted);
      line-height: 1.65;
      font-size: 0.96rem;
    }}
    .swatch-group {{
      display: grid;
      gap: 0.75rem;
      margin-top: 1.5rem;
    }}
    .swatch {{
      display: flex;
      align-items: center;
      gap: 0.85rem;
      padding: 0.9rem 1.1rem;
      border-radius: 14px;
      border: 1px solid var(--border);
      background: color-mix(in srgb, var(--bg) 55%, transparent);
      color: var(--ink);
      font-family: var(--font-mono);
      font-size: 0.8rem;
      letter-spacing: 0.06em;
      cursor: pointer;
      transition: border-color 0.25s ease, transform 0.25s ease;
    }}
    .swatch.active, .swatch:hover {{
      border-color: var(--accent);
      transform: translateX(6px);
    }}
    .dot {{
      width: 18px; height: 18px; border-radius: 50%;
      border: 1px solid rgba(255,255,255,0.28);
      flex-shrink: 0;
    }}
    .footer-bar {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      padding-top: 1.25rem;
      border-top: 1px solid var(--border);
    }}
    .price {{
      font-family: var(--font-display);
      font-size: 1.65rem;
      color: var(--accent-2);
    }}
    .cta {{
      padding: 0.9rem 1.6rem;
      border-radius: 999px;
      border: none;
      background: var(--accent);
      color: var(--bg);
      font-family: var(--font-mono);
      font-size: 0.78rem;
      font-weight: 600;
      letter-spacing: 0.1em;
      text-transform: uppercase;
      cursor: pointer;
    }}
  </style>
  <script type="importmap">
    {{ "imports": {{ "three": "https://unpkg.com/three@0.170.0/build/three.module.js" }} }}
  </script>
</head>
<body>
  <div class="studio">
    <div class="stage-wrap">
      <canvas id="stage"></canvas>
      <div class="stage-label">DRAG OR SELECT FINISH · THREE.JS PBR + GSAP</div>
    </div>
    <aside class="controls">
      <div>
        <div class="kicker">{spec['brand']} // 3D STUDIO</div>
        <h1>{spec['product']}</h1>
        <p class="desc">{spec['desc']}</p>
        <div class="swatch-group">
{swatches_html}
        </div>
      </div>
      <div class="footer-bar">
        <div class="price">{spec['price']}</div>
        <button class="cta">Configure Edition</button>
      </div>
    </aside>
  </div>

  <script src="https://cdn.jsdelivr.net/npm/gsap@3.12.7/dist/gsap.min.js"></script>
  <script type="module">
    import * as THREE from 'three';

    const swatches = [
      {swatches_js}
    ];

    const canvas = document.getElementById('stage');
    const wrap = canvas.parentElement;
    const renderer = new THREE.WebGLRenderer({{ canvas, antialias: true, alpha: true }});
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.setSize(wrap.clientWidth, wrap.clientHeight);
    renderer.toneMapping = THREE.ACESFilmicToneMapping;

    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(40, wrap.clientWidth / wrap.clientHeight, 0.1, 100);
    camera.position.set(...swatches[0].cam);

    scene.add(new THREE.AmbientLight(0xffffff, 0.55));
    const key = new THREE.DirectionalLight({p['three_key']}, 3.0);
    key.position.set(5, 7, 5);
    const rim = new THREE.PointLight({p['three_fill']}, 3.4, 20);
    rim.position.set(-4, -2, 4);
    scene.add(key, rim);

    const group = new THREE.Group();
    const primaryMat = new THREE.MeshPhysicalMaterial({{
      color: new THREE.Color(swatches[0].color),
      metalness: swatches[0].metalness,
      roughness: swatches[0].roughness,
      clearcoat: 0.9,
      clearcoatRoughness: 0.14
    }});
    const ringMat = new THREE.MeshStandardMaterial({{
      color: {p['three_key']}, metalness: 0.9, roughness: 0.2
    }});

    const bodyMesh = new THREE.Mesh(new THREE.TorusKnotGeometry(1.15, 0.36, 200, 32), primaryMat);
    const orbitRing = new THREE.Mesh(new THREE.TorusGeometry(2.05, 0.035, 20, 120), ringMat);
    orbitRing.rotation.x = Math.PI * 0.35;
    group.add(bodyMesh, orbitRing);
    scene.add(group);

    let dragX = 0, isDown = false, lastX = 0;
    canvas.addEventListener('pointerdown', (e) => {{ isDown = true; lastX = e.clientX; }});
    window.addEventListener('pointerup', () => {{ isDown = false; }});
    window.addEventListener('pointermove', (e) => {{
      if (!isDown) return;
      dragX += (e.clientX - lastX) * 0.008;
      lastX = e.clientX;
    }});

    document.querySelectorAll('.swatch').forEach((btn) => {{
      btn.addEventListener('click', () => {{
        document.querySelectorAll('.swatch').forEach((b) => b.classList.remove('active'));
        btn.classList.add('active');
        const s = swatches[Number(btn.dataset.idx)];
        const targetColor = new THREE.Color(s.color);
        gsap.to(primaryMat.color, {{ r: targetColor.r, g: targetColor.g, b: targetColor.b, duration: 0.8, ease: 'power2.out' }});
        gsap.to(primaryMat, {{ metalness: s.metalness, roughness: s.roughness, duration: 0.8 }});
        gsap.to(camera.position, {{ x: s.cam[0], y: s.cam[1], z: s.cam[2], duration: 1.05, ease: 'power3.inOut' }});
        gsap.fromTo(group.scale, {{ x: 0.94, y: 0.94, z: 0.94 }}, {{ x: 1, y: 1, z: 1, duration: 0.7, ease: 'elastic.out(1, 0.5)' }});
      }});
    }});

    gsap.from('.controls > div > *', {{ y: 26, opacity: 0, stagger: 0.08, duration: 0.8, ease: 'power3.out' }});

    const clock = new THREE.Clock();
    function tick() {{
      requestAnimationFrame(tick);
      const t = clock.getElapsedTime();
      group.rotation.y = t * 0.25 + dragX;
      orbitRing.rotation.z = -t * 0.18;
      camera.lookAt(0, 0, 0);
      renderer.render(scene, camera);
    }}
    tick();

    window.addEventListener('resize', () => {{
      camera.aspect = wrap.clientWidth / wrap.clientHeight;
      camera.updateProjectionMatrix();
      renderer.setSize(wrap.clientWidth, wrap.clientHeight);
    }});
  </script>
</body>
</html>"""

    header = (
        f"### Art Direction — {spec['brand']} 3D Configurator\n"
        f"- **Palette ({p['name']}):** `--bg: {p['bg']}`, `--surface: {p['surface']}`, `--accent: {p['accent']}`, `--accent-2: {p['accent_2']}`\n"
        f"- **3D Material Engine:** Interactive Three.js `MeshPhysicalMaterial` stage with drag rotation and live PBR finish interpolation.\n"
        f"- **GSAP Choreography:** Smooth RGB/roughness/metalness tweening, `power3.inOut` camera glides, and elastic scale feedback on swatch click.\n\n"
    )
    return {
        "id": spec["id"],
        "category": "3d_configurator",
        "palette": spec["palette"],
        "prompt": spec["prompt"],
        "response": header + f"```html\n{html}\n```",
    }


def build_design_system_showcase(palette_key: dict, domain: str, prompt: str) -> dict:
    """Art-directed Color System + Typography Scale + GSAP Motion Spec + Live Token Showcase."""
    p = PALETTES[palette_key]
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{p['name']} — Design System & GSAP Motion Spec</title>
  <link href="{p['fonts_url']}" rel="stylesheet" />
  <style>
    :root {{
      --bg: {p['bg']};
      --surface: {p['surface']};
      --surface-alt: {p['surface_alt']};
      --ink: {p['ink']};
      --muted: {p['muted']};
      --accent: {p['accent']};
      --accent-2: {p['accent_2']};
      --border: {p['border']};
      --font-display: '{p['display_font']}', sans-serif;
      --font-serif: '{p['serif_font']}', serif;
      --font-body: '{p['body_font']}', sans-serif;
      --font-mono: '{p['mono_font']}', monospace;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      background: var(--bg);
      color: var(--ink);
      font-family: var(--font-body);
      padding: clamp(1.5rem, 5vw, 4.5rem);
      max-width: 1240px;
      margin: 0 auto;
    }}
    .kicker {{
      font-family: var(--font-mono);
      font-size: 0.76rem;
      letter-spacing: 0.16em;
      text-transform: uppercase;
      color: var(--accent);
      margin-bottom: 0.9rem;
    }}
    h1 {{
      font-family: var(--font-display);
      font-size: clamp(2.6rem, 6vw, 5.2rem);
      line-height: 0.96;
      letter-spacing: -0.03em;
      margin-bottom: 1.2rem;
    }}
    .lead {{
      max-width: 60ch;
      color: var(--muted);
      line-height: 1.65;
      margin-bottom: 3rem;
    }}
    .swatches {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(165px, 1fr));
      gap: 1rem;
      margin-bottom: 3.5rem;
    }}
    .chip {{
      border: 1px solid var(--border);
      border-radius: 16px;
      overflow: hidden;
      background: var(--surface);
    }}
    .chip-fill {{ height: 92px; }}
    .chip-meta {{
      padding: 0.9rem 1rem;
      font-family: var(--font-mono);
      font-size: 0.74rem;
      display: flex;
      justify-content: space-between;
    }}
    .motion-row {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
      gap: 1.25rem;
    }}
    .motion-card {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 18px;
      padding: 1.6rem;
    }}
    .motion-card h3 {{
      font-family: var(--font-display);
      font-size: 1.35rem;
      margin-bottom: 0.5rem;
    }}
    .motion-card p {{
      color: var(--muted);
      font-size: 0.92rem;
      line-height: 1.6;
      margin-bottom: 1.2rem;
    }}
    .demo-bar {{
      height: 6px;
      border-radius: 999px;
      background: var(--surface-alt);
      overflow: hidden;
    }}
    .demo-fill {{
      height: 100%;
      width: 35%;
      background: linear-gradient(90deg, var(--accent), var(--accent-2));
      border-radius: 999px;
    }}
  </style>
</head>
<body>
  <div class="kicker">DESIGN SYSTEM // {domain.upper()}</div>
  <h1>{p['name']}</h1>
  <p class="lead">Bespoke {p['mode']}-mode color architecture, editorial typography pairing ({p['display_font']} + {p['serif_font']}), and GSAP easing grammar calibrated for {domain}.</p>

  <section class="swatches">
    <div class="chip"><div class="chip-fill" style="background:var(--bg)"></div><div class="chip-meta"><span>--bg</span><span>{p['bg']}</span></div></div>
    <div class="chip"><div class="chip-fill" style="background:var(--surface)"></div><div class="chip-meta"><span>--surface</span><span>{p['surface']}</span></div></div>
    <div class="chip"><div class="chip-fill" style="background:var(--ink)"></div><div class="chip-meta"><span>--ink</span><span>{p['ink']}</span></div></div>
    <div class="chip"><div class="chip-fill" style="background:var(--accent)"></div><div class="chip-meta"><span>--accent</span><span>{p['accent']}</span></div></div>
    <div class="chip"><div class="chip-fill" style="background:var(--accent-2)"></div><div class="chip-meta"><span>--accent-2</span><span>{p['accent_2']}</span></div></div>
  </section>

  <section class="motion-row">
    <div class="motion-card">
      <h3>Editorial Reveal</h3>
      <p><code>power4.out</code> · 1.1s · Stagger 0.12s. Used for hero display lines and chapter titles.</p>
      <div class="demo-bar"><div class="demo-fill" data-ease="power4.out"></div></div>
    </div>
    <div class="motion-card">
      <h3>Camera Glide</h3>
      <p><code>power3.inOut</code> · 1.2s · Scrubbed via ScrollTrigger for Three.js camera choreography.</p>
      <div class="demo-bar"><div class="demo-fill" data-ease="power3.inOut"></div></div>
    </div>
    <div class="motion-card">
      <h3>Tactile Snap</h3>
      <p><code>elastic.out(1, 0.48)</code> · 0.65s · Magnetic buttons and interactive 3D swatch confirmation.</p>
      <div class="demo-bar"><div class="demo-fill" data-ease="elastic.out(1, 0.48)"></div></div>
    </div>
  </section>

  <script src="https://cdn.jsdelivr.net/npm/gsap@3.12.7/dist/gsap.min.js"></script>
  <script>
    gsap.from('.chip', {{ y: 30, opacity: 0, stagger: 0.08, duration: 0.8, ease: 'power3.out' }});
    document.querySelectorAll('.demo-fill').forEach((bar) => {{
      gsap.to(bar, {{
        width: '100%',
        duration: 1.35,
        ease: bar.dataset.ease,
        repeat: -1,
        yoyo: true,
        repeatDelay: 0.45
      }});
    }});
  </script>
</body>
</html>"""

    header = (
        f"### Art Direction — {p['name']} Design System ({domain})\n"
        f"- **Tokens ({p['mode'].title()} Mode):** `--bg: {p['bg']}`, `--surface: {p['surface']}`, `--surface-alt: {p['surface_alt']}`, `--ink: {p['ink']}`, `--muted: {p['muted']}`, `--accent: {p['accent']}`, `--accent-2: {p['accent_2']}`\n"
        f"- **Typography:** `{p['display_font']}` (Display) + `{p['serif_font']}` (Editorial Italic) + `{p['body_font']}` (Body) + `{p['mono_font']}` (Labels)\n"
        f"- **Three.js Lighting Pairing:** Key `{p['three_key']}`, Fill `{p['three_fill']}`, Rim `{p['three_rim']}`\n"
        f"- **GSAP Easing Grammar:** `power4.out` (entrances), `power3.inOut` (3D camera), `elastic.out(1, 0.48)` (tactile UI).\n\n"
    )
    return {
        "id": f"sys_{palette_key}",
        "category": "design_system",
        "palette": palette_key,
        "prompt": prompt,
        "response": header + f"```html\n{html}\n```",
    }


CONFIGURATOR_SPECS = [
    {
        "id": "cfg_obsidian_headphone",
        "palette": "obsidian_copper",
        "brand": "AURALIS LAB",
        "product": "Monolith Reference I",
        "desc": "Explore machined acoustic shells in real-time WebGL. Click any finish to smoothly interpolate PBR metalness, roughness, and camera framing.",
        "price": "$1,850",
        "prompt": "Build an interactive 3D product configurator in Three.js and GSAP where users can switch luxury hardware finishes with smooth color, metalness, and camera transitions. Use an Obsidian & Molten Copper theme.",
        "swatches": [
            {"name": "Molten Copper", "color": "#D96B27", "metalness": 0.92, "roughness": 0.18, "cam": [0.2, 0.4, 5.4]},
            {"name": "Brushed Obsidian", "color": "#242022", "metalness": 0.85, "roughness": 0.32, "cam": [-1.8, 0.9, 4.9]},
            {"name": "Champagne Brass", "color": "#E6C28B", "metalness": 0.95, "roughness": 0.14, "cam": [1.9, -0.4, 5.0]},
        ],
    },
    {
        "id": "cfg_nordic_ceramic",
        "palette": "nordic_glacier",
        "brand": "KINETA OBJECTS",
        "product": "Sculpted Acoustic Vessel",
        "desc": "Light-mode industrial 3D configurator demonstrating matte ceramic, anodized cobalt, and signal-orange lacquer finishes.",
        "price": "$640",
        "prompt": "Create a clean light-mode Three.js 3D product configurator with GSAP camera transitions and live PBR finish swatches using a Nordic Glacier & Signal Orange palette.",
        "swatches": [
            {"name": "Signal Orange Lacquer", "color": "#FF5A1F", "metalness": 0.25, "roughness": 0.15, "cam": [0.0, 0.5, 5.5]},
            {"name": "Fjord Cobalt", "color": "#1D4ED8", "metalness": 0.55, "roughness": 0.22, "cam": [2.0, 0.8, 4.8]},
            {"name": "Glacier Ceramic", "color": "#DCE5EE", "metalness": 0.08, "roughness": 0.45, "cam": [-1.8, -0.3, 5.1]},
        ],
    },
    {
        "id": "cfg_emerald_jewelry",
        "palette": "emerald_brass",
        "brand": "ATELIER VERDE",
        "product": "Botanical Signet Sculpture",
        "desc": "Interactive 3D luxury object showcase pairing deep emerald enamel, antique gold, and smoked bronze with cinematic GSAP camera focus.",
        "price": "$2,400",
        "prompt": "Design a luxury 3D configurator for Atelier Verde using an Emerald Conservatory & Antique Brass color scheme, Three.js MeshPhysicalMaterial, and GSAP animations.",
        "swatches": [
            {"name": "Antique Brass", "color": "#D4AF37", "metalness": 0.94, "roughness": 0.16, "cam": [0.3, 0.4, 5.3]},
            {"name": "Emerald Enamel", "color": "#1B7A5C", "metalness": 0.35, "roughness": 0.12, "cam": [-1.9, 0.7, 4.9]},
            {"name": "Smoked Bronze", "color": "#6E5239", "metalness": 0.88, "roughness": 0.26, "cam": [1.8, -0.5, 5.0]},
        ],
    },
]

DESIGN_SYSTEM_SPECS = [
    ("obsidian_copper", "Luxury Hardware & Horology", "Give me a rich dark-mode design system (no generic purple/blue!) with CSS variables, typography pairing, Three.js lighting hex codes, and live GSAP easing demos for a luxury hardware brand."),
    ("terracotta_limestone", "Mediterranean Architecture & Hospitality", "Create a warm light-mode editorial design system inspired by terracotta and limestone with CSS tokens, typography, and animated GSAP motion curves."),
    ("abyssal_biolum", "Deep-Sea & Sci-Fi Interactive Storytelling", "Design a cinematic bioluminescent color system and GSAP motion token showcase for a sci-fi or deep-sea 3D storytelling website."),
    ("brutalist_acid", "Avant-Garde Creative Studio", "Build a brutalist editorial color palette and GSAP motion grammar with warm newsprint, pitch black, acid lime, and signal red."),
    ("noir_velvet", "Haute Couture & Fragrance", "Design a high-fashion dark color system with Noir Velvet, Champagne Rose, and crimson accents, including live GSAP easing previews."),
    ("alabaster_vermilion", "Swiss Museum & Editorial Archive", "Give me a museum-grade Swiss light-mode design system using warm alabaster, vermilion ink, and deep slate blue with GSAP motion specs."),
    ("dune_ochre", "Aerospace & Expedition Storytelling", "Create a desert-inspired aerospace color system (Dune Ochre, Solar Flare, muted teal) with Three.js lighting values and GSAP easing tokens."),
    ("dusk_citrine", "Cinema & Cultural Festival", "Build a dusk plum and citrine gold design system with editorial serif typography and animated GSAP motion guidelines."),
]
