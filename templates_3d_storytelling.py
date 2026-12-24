"""Full-page 3D Storytelling templates using Three.js + GSAP ScrollTrigger.
Each archetype builds a genuinely distinct Three.js scene rig, lighting setup,
camera choreography, and editorial narrative layout.
"""

from palettes import PALETTES


def _art_direction_header(title: str, palette: dict, scene_desc: str, motion_desc: str) -> str:
    return (
        f"### Art Direction — {title}\n"
        f"- **Palette ({palette['name']} — {palette['mode'].title()} Mode):** "
        f"`--bg: {palette['bg']}`, `--surface: {palette['surface']}`, `--ink: {palette['ink']}`, "
        f"`--muted: {palette['muted']}`, `--accent: {palette['accent']}`, `--accent-2: {palette['accent_2']}`\n"
        f"- **Typography:** Display `{palette['display_font']}`, Editorial Accent `{palette['serif_font']}`, "
        f"Body `{palette['body_font']}`, Technical Mono `{palette['mono_font']}`\n"
        f"- **3D Scene Architecture:** {scene_desc}\n"
        f"- **GSAP Choreography:** {motion_desc}\n\n"
    )


def build_orbital_storytelling(spec: dict) -> dict:
    """Multi-chapter 3D orbital/kinetic sculpture storytelling experience."""
    p = PALETTES[spec["palette"]]
    chapters = spec["chapters"]
    scene_rig = spec["scene_rig"]

    if scene_rig == "horology":
        scene_js = f"""
  // Precision Horology / Mechanical Ring Assembly
  const coreGroup = new THREE.Group();
  scene.add(coreGroup);

  const brassMat = new THREE.MeshStandardMaterial({{
    color: {p['three_key']}, metalness: 0.92, roughness: 0.18
  }});
  const darkMat = new THREE.MeshStandardMaterial({{
    color: 0x1a1718, metalness: 0.85, roughness: 0.35
  }});
  const accentMat = new THREE.MeshStandardMaterial({{
    color: {p['three_fill']}, metalness: 0.78, roughness: 0.22,
    emissive: {p['three_fill']}, emissiveIntensity: 0.22
  }});

  const outerRing = new THREE.Mesh(new THREE.TorusGeometry(2.1, 0.08, 32, 120), brassMat);
  const midRing = new THREE.Mesh(new THREE.TorusGeometry(1.55, 0.055, 28, 100), darkMat);
  const innerRing = new THREE.Mesh(new THREE.TorusGeometry(1.05, 0.04, 24, 96), accentMat);
  const balanceCore = new THREE.Mesh(new THREE.OctahedronGeometry(0.58, 1), brassMat);
  const wireHalo = new THREE.Mesh(
    new THREE.IcosahedronGeometry(2.55, 1),
    new THREE.MeshBasicMaterial({{ color: {p['three_key']}, wireframe: true, transparent: true, opacity: 0.12 }})
  );

  // Add 12 hour-marker ticks around the outer ring
  const ticks = new THREE.Group();
  for (let i = 0; i < 12; i++) {{
    const angle = (i / 12) * Math.PI * 2;
    const tick = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.24, 0.06), i % 3 === 0 ? accentMat : brassMat);
    tick.position.set(Math.cos(angle) * 2.1, Math.sin(angle) * 2.1, 0.12);
    tick.rotation.z = angle + Math.PI / 2;
    ticks.add(tick);
  }}

  coreGroup.add(outerRing, midRing, innerRing, balanceCore, wireHalo, ticks);
  const animTargets = {{ outerRing, midRing, innerRing, balanceCore, wireHalo }};
"""
        tick_js = """
    animTargets.outerRing.rotation.z += 0.0018;
    animTargets.midRing.rotation.x += 0.0042;
    animTargets.midRing.rotation.y += 0.0025;
    animTargets.innerRing.rotation.y -= 0.006;
    animTargets.balanceCore.rotation.x += 0.005;
    animTargets.balanceCore.rotation.y += 0.007;
    animTargets.wireHalo.rotation.y -= 0.0012;
"""
    elif scene_rig == "monolith":
        scene_js = f"""
  // Floating Architectural Monolith Cluster
  const coreGroup = new THREE.Group();
  scene.add(coreGroup);

  const stoneMat = new THREE.MeshStandardMaterial({{
    color: {p['three_key']}, metalness: 0.25, roughness: 0.45
  }});
  const accentMat = new THREE.MeshStandardMaterial({{
    color: {p['three_fill']}, metalness: 0.65, roughness: 0.25,
    emissive: {p['three_fill']}, emissiveIntensity: 0.18
  }});
  const glassMat = new THREE.MeshPhysicalMaterial({{
    color: {p['three_rim']}, metalness: 0.1, roughness: 0.08,
    transmission: 0.72, thickness: 1.2, transparent: true, opacity: 0.9
  }});

  const slabs = [];
  const configs = [
    [0, 0, 0, 1.3, 3.2, 0.35, stoneMat],
    [-1.4, 0.4, -0.8, 0.9, 2.3, 0.28, glassMat],
    [1.45, -0.35, -0.6, 0.85, 2.5, 0.28, stoneMat],
    [0.2, 0.1, 0.75, 0.42, 1.9, 0.42, accentMat],
    [-0.75, -1.1, 0.5, 1.8, 0.18, 0.9, stoneMat],
  ];
  configs.forEach(([x, y, z, w, h, d, mat], i) => {{
    const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat);
    m.position.set(x, y, z);
    m.userData.baseY = y;
    m.userData.phase = i * 1.15;
    coreGroup.add(m);
    slabs.push(m);
  }});

  const orbitalArc = new THREE.Mesh(
    new THREE.TorusGeometry(2.6, 0.018, 16, 120),
    new THREE.MeshBasicMaterial({{ color: {p['three_fill']}, transparent: true, opacity: 0.55 }})
  );
  orbitalArc.rotation.x = Math.PI * 0.38;
  coreGroup.add(orbitalArc);
"""
        tick_js = """
    slabs.forEach((slab) => {
      slab.position.y = slab.userData.baseY + Math.sin(t * 0.9 + slab.userData.phase) * 0.12;
    });
    orbitalArc.rotation.z = t * 0.14;
"""
    else:
        scene_js = f"""
  // Sculptural Bioluminescent / Orbital Core + Flowing Particle Field
  const coreGroup = new THREE.Group();
  scene.add(coreGroup);

  const knotGeo = new THREE.TorusKnotGeometry(1.25, 0.34, 220, 36, 2, 3);
  const knotMat = new THREE.MeshPhysicalMaterial({{
    color: {p['three_key']},
    emissive: {p['three_fill']},
    emissiveIntensity: 0.24,
    metalness: 0.72,
    roughness: 0.18,
    clearcoat: 1.0,
    clearcoatRoughness: 0.12
  }});
  const heroMesh = new THREE.Mesh(knotGeo, knotMat);
  coreGroup.add(heroMesh);

  const cageMesh = new THREE.Mesh(
    new THREE.IcosahedronGeometry(2.45, 2),
    new THREE.MeshBasicMaterial({{ color: {p['three_fill']}, wireframe: true, transparent: true, opacity: 0.1 }})
  );
  coreGroup.add(cageMesh);
"""
        tick_js = """
    heroMesh.rotation.x = t * 0.22;
    heroMesh.rotation.y = t * 0.31;
    cageMesh.rotation.y = -t * 0.08;
    cageMesh.rotation.z = t * 0.05;
"""

    chapter_html = "\n".join(
        f"""      <section class="chapter" data-chapter="{idx}">
        <div class="chapter-card">
          <span class="eyebrow">0{idx + 1} / {ch['tag']}</span>
          <h2>{ch['title']}</h2>
          <p>{ch['body']}</p>
          <div class="metrics">
            <div><span class="m-val">{ch['stat_val']}</span><span class="m-lbl">{ch['stat_lbl']}</span></div>
            <div><span class="m-val">{ch['stat2_val']}</span><span class="m-lbl">{ch['stat2_lbl']}</span></div>
          </div>
        </div>
      </section>"""
        for idx, ch in enumerate(chapters)
    )

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{spec['brand']} — {spec['subtitle']}</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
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
    html {{ scroll-behavior: smooth; background: var(--bg); color: var(--ink); }}
    body {{
      font-family: var(--font-body);
      background: var(--bg);
      color: var(--ink);
      overflow-x: hidden;
      -webkit-font-smoothing: antialiased;
    }}
    #webgl-stage {{
      position: fixed;
      inset: 0;
      width: 100vw;
      height: 100vh;
      z-index: 0;
      pointer-events: none;
    }}
    .grain-overlay {{
      position: fixed;
      inset: 0;
      z-index: 1;
      pointer-events: none;
      opacity: 0.045;
      background-image: radial-gradient(var(--ink) 0.6px, transparent 0.6px);
      background-size: 4px 4px;
    }}
    .progress-rail {{
      position: fixed;
      top: 0; left: 0; right: 0;
      height: 2px;
      z-index: 40;
      background: var(--border);
    }}
    .progress-fill {{
      height: 100%;
      width: 0%;
      background: linear-gradient(90deg, var(--accent), var(--accent-2));
    }}
    header.nav {{
      position: fixed;
      top: 0; left: 0; right: 0;
      z-index: 30;
      display: flex;
      justify-content: space-between;
      align-items: center;
      padding: 1.4rem clamp(1.5rem, 5vw, 4rem);
      backdrop-filter: blur(12px);
      border-bottom: 1px solid var(--border);
      background: color-mix(in srgb, var(--bg) 72%, transparent);
    }}
    .brand {{
      font-family: var(--font-display);
      font-weight: 700;
      letter-spacing: 0.14em;
      text-transform: uppercase;
      font-size: 0.95rem;
      display: flex;
      align-items: center;
      gap: 0.65rem;
    }}
    .brand-dot {{
      width: 9px; height: 9px; border-radius: 50%;
      background: var(--accent);
      box-shadow: 0 0 18px var(--accent);
    }}
    .nav-meta {{
      font-family: var(--font-mono);
      font-size: 0.75rem;
      color: var(--muted);
      letter-spacing: 0.08em;
      text-transform: uppercase;
    }}
    .cta-pill {{
      font-family: var(--font-mono);
      font-size: 0.78rem;
      text-transform: uppercase;
      letter-spacing: 0.1em;
      padding: 0.65rem 1.25rem;
      border-radius: 999px;
      border: 1px solid var(--accent);
      background: transparent;
      color: var(--ink);
      cursor: pointer;
      transition: background 0.3s ease, color 0.3s ease, transform 0.25s ease;
    }}
    .cta-pill:hover {{
      background: var(--accent);
      color: var(--bg);
      transform: translateY(-2px);
    }}
    main {{ position: relative; z-index: 10; }}
    .hero {{
      min-height: 100vh;
      display: grid;
      align-content: end;
      padding: 7rem clamp(1.5rem, 5vw, 4.5rem) clamp(3rem, 7vh, 5.5rem);
      max-width: 1120px;
    }}
    .hero-kicker {{
      font-family: var(--font-mono);
      font-size: 0.8rem;
      letter-spacing: 0.18em;
      text-transform: uppercase;
      color: var(--accent);
      margin-bottom: 1.25rem;
    }}
    .hero h1 {{
      font-family: var(--font-display);
      font-size: clamp(3.1rem, 8.2vw, 7.2rem);
      line-height: 0.94;
      letter-spacing: -0.03em;
      margin-bottom: 1.5rem;
    }}
    .hero h1 em {{
      font-family: var(--font-serif);
      font-style: italic;
      font-weight: 400;
      color: var(--accent-2);
    }}
    .hero-sub {{
      max-width: 56ch;
      font-size: clamp(1rem, 1.4vw, 1.2rem);
      line-height: 1.65;
      color: var(--muted);
      margin-bottom: 2.2rem;
    }}
    .scroll-cue {{
      display: inline-flex;
      align-items: center;
      gap: 0.9rem;
      font-family: var(--font-mono);
      font-size: 0.76rem;
      letter-spacing: 0.14em;
      text-transform: uppercase;
      color: var(--ink);
    }}
    .scroll-line {{
      width: 54px; height: 1px;
      background: var(--accent);
      transform-origin: left;
    }}
    .chapter {{
      min-height: 100vh;
      display: flex;
      align-items: center;
      padding: 5rem clamp(1.5rem, 6vw, 5rem);
    }}
    .chapter:nth-of-type(even) {{ justify-content: flex-end; }}
    .chapter-card {{
      width: min(520px, 100%);
      padding: clamp(1.8rem, 3.5vw, 2.8rem);
      border-radius: 20px;
      border: 1px solid var(--border);
      background: color-mix(in srgb, var(--surface) 78%, transparent);
      backdrop-filter: blur(18px);
      box-shadow: 0 28px 80px rgba(0, 0, 0, 0.28);
    }}
    .eyebrow {{
      display: inline-block;
      font-family: var(--font-mono);
      font-size: 0.74rem;
      letter-spacing: 0.16em;
      text-transform: uppercase;
      color: var(--accent);
      margin-bottom: 0.9rem;
    }}
    .chapter-card h2 {{
      font-family: var(--font-display);
      font-size: clamp(1.85rem, 3.2vw, 2.6rem);
      line-height: 1.08;
      letter-spacing: -0.02em;
      margin-bottom: 1rem;
    }}
    .chapter-card p {{
      color: var(--muted);
      line-height: 1.7;
      font-size: 0.98rem;
      margin-bottom: 1.6rem;
    }}
    .metrics {{
      display: grid;
      grid-template-columns: repeat(2, 1fr);
      gap: 1rem;
      padding-top: 1.25rem;
      border-top: 1px solid var(--border);
    }}
    .m-val {{
      display: block;
      font-family: var(--font-display);
      font-size: 1.55rem;
      color: var(--accent-2);
    }}
    .m-lbl {{
      font-family: var(--font-mono);
      font-size: 0.7rem;
      text-transform: uppercase;
      letter-spacing: 0.1em;
      color: var(--muted);
    }}
    footer.finale {{
      min-height: 70vh;
      display: grid;
      place-items: center;
      text-align: center;
      padding: 5rem 1.5rem;
      border-top: 1px solid var(--border);
      background: linear-gradient(180deg, transparent, color-mix(in srgb, var(--bg) 92%, transparent));
    }}
    .finale h2 {{
      font-family: var(--font-display);
      font-size: clamp(2.4rem, 5.5vw, 4.8rem);
      max-width: 16ch;
      line-height: 1.02;
      margin-bottom: 1.5rem;
    }}
  </style>
  <script type="importmap">
    {{
      "imports": {{
        "three": "https://unpkg.com/three@0.170.0/build/three.module.js"
      }}
    }}
  </script>
</head>
<body>
  <canvas id="webgl-stage"></canvas>
  <div class="grain-overlay"></div>
  <div class="progress-rail"><div class="progress-fill"></div></div>

  <header class="nav">
    <div class="brand"><span class="brand-dot"></span>{spec['brand']}</div>
    <div class="nav-meta">{spec['nav_meta']}</div>
    <button class="cta-pill">{spec['cta']}</button>
  </header>

  <main>
    <section class="hero">
      <div class="hero-kicker">{spec['kicker']}</div>
      <h1>{spec['hero_line1']}<br /><em>{spec['hero_em']}</em></h1>
      <p class="hero-sub">{spec['hero_sub']}</p>
      <div class="scroll-cue"><span class="scroll-line"></span>Scroll to choreograph the scene</div>
    </section>

{chapter_html}

    <footer class="finale">
      <div>
        <div class="eyebrow">FINALE / {spec['brand']}</div>
        <h2>{spec['finale_title']}</h2>
        <button class="cta-pill">{spec['finale_cta']}</button>
      </div>
    </footer>
  </main>

  <script src="https://cdn.jsdelivr.net/npm/gsap@3.12.7/dist/gsap.min.js"></script>
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.12.7/dist/ScrollTrigger.min.js"></script>
  <script type="module">
    import * as THREE from 'three';

    const canvas = document.getElementById('webgl-stage');
    const renderer = new THREE.WebGLRenderer({{ canvas, antialias: true, alpha: true }});
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.setSize(window.innerWidth, window.innerHeight);
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.15;

    const scene = new THREE.Scene();
    scene.fog = new THREE.FogExp2({p['three_bg']}, 0.065);

    const camera = new THREE.PerspectiveCamera(42, window.innerWidth / window.innerHeight, 0.1, 100);
    camera.position.set(0.4, 0.3, 6.8);

    // Three-point editorial lighting
    const ambient = new THREE.AmbientLight(0xffffff, {0.75 if p['mode'] == 'light' else 0.35});
    const keyLight = new THREE.DirectionalLight({p['three_key']}, 2.8);
    keyLight.position.set(5, 6, 5);
    const fillLight = new THREE.PointLight({p['three_fill']}, 3.6, 18);
    fillLight.position.set(-4, -2, 4);
    const rimLight = new THREE.PointLight({p['three_rim']}, 2.4, 20);
    rimLight.position.set(0, 4, -5);
    scene.add(ambient, keyLight, fillLight, rimLight);

{scene_js}

    // Ambient floating dust motes for atmospheric depth
    const count = 650;
    const positions = new Float32Array(count * 3);
    for (let i = 0; i < count; i++) {{
      positions[i * 3] = (Math.random() - 0.5) * 18;
      positions[i * 3 + 1] = (Math.random() - 0.5) * 14;
      positions[i * 3 + 2] = (Math.random() - 0.5) * 16;
    }}
    const dustGeo = new THREE.BufferGeometry();
    dustGeo.setAttribute('position', new THREE.BufferAttribute(positions, 3));
    const dustMat = new THREE.PointsMaterial({{
      color: {p['three_key']}, size: 0.032, transparent: true, opacity: 0.45
    }});
    const dust = new THREE.Points(dustGeo, dustMat);
    scene.add(dust);

    // Pointer parallax
    const pointer = {{ x: 0, y: 0, tx: 0, ty: 0 }};
    window.addEventListener('pointermove', (e) => {{
      pointer.tx = (e.clientX / window.innerWidth - 0.5) * 2;
      pointer.ty = (e.clientY / window.innerHeight - 0.5) * 2;
    }});

    // GSAP ScrollTrigger Choreography
    gsap.registerPlugin(ScrollTrigger);

    // Hero entrance stagger
    gsap.from('.hero-kicker, .hero h1, .hero-sub, .scroll-cue', {{
      y: 44, opacity: 0, duration: 1.1, stagger: 0.12, ease: 'power4.out'
    }});

    // Global scroll progress bar
    gsap.to('.progress-fill', {{
      width: '100%',
      ease: 'none',
      scrollTrigger: {{ trigger: 'main', start: 'top top', end: 'bottom bottom', scrub: true }}
    }});

    // Camera + 3D rig scroll timeline across chapters
    const masterTl = gsap.timeline({{
      scrollTrigger: {{
        trigger: 'main',
        start: 'top top',
        end: 'bottom bottom',
        scrub: 1.35
      }}
    }});

    masterTl
      .to(camera.position, {{ x: 2.2, y: 0.8, z: 5.1, duration: 1 }}, 0)
      .to(coreGroup.rotation, {{ y: Math.PI * 0.75, x: 0.28, duration: 1 }}, 0)
      .to(camera.position, {{ x: -2.1, y: -0.4, z: 4.5, duration: 1 }}, 1)
      .to(coreGroup.rotation, {{ y: Math.PI * 1.65, x: -0.22, duration: 1 }}, 1)
      .to(fillLight.position, {{ x: 4.5, y: 2.5, z: 3.5, duration: 1 }}, 1)
      .to(camera.position, {{ x: 0.0, y: 1.4, z: 5.8, duration: 1 }}, 2)
      .to(coreGroup.rotation, {{ y: Math.PI * 2.4, x: 0.1, duration: 1 }}, 2);

    // Chapter card reveals
    document.querySelectorAll('.chapter-card').forEach((card) => {{
      gsap.from(card, {{
        y: 65, opacity: 0, duration: 0.95, ease: 'power3.out',
        scrollTrigger: {{ trigger: card, start: 'top 80%', toggleActions: 'play none none reverse' }}
      }});
    }});

    const clock = new THREE.Clock();
    function animate() {{
      requestAnimationFrame(animate);
      const t = clock.getElapsedTime();
      pointer.x += (pointer.tx - pointer.x) * 0.05;
      pointer.y += (pointer.ty - pointer.y) * 0.05;
      coreGroup.position.x = pointer.x * 0.28;
      coreGroup.position.y = -pointer.y * 0.22;
      dust.rotation.y = t * 0.025;
{tick_js}
      camera.lookAt(0, 0, 0);
      renderer.render(scene, camera);
    }}
    animate();

    window.addEventListener('resize', () => {{
      camera.aspect = window.innerWidth / window.innerHeight;
      camera.updateProjectionMatrix();
      renderer.setSize(window.innerWidth, window.innerHeight);
    }});
  </script>
</body>
</html>"""

    assistant_reply = (
        _art_direction_header(
            spec["brand"],
            p,
            spec["scene_desc"],
            "Staggered `power4.out` hero reveal, scrubbed ScrollTrigger camera & 3D rig timeline across narrative chapters, pointer parallax, and scroll-linked progress rail.",
        )
        + f"```html\n{html}\n```"
    )
    return {
        "id": spec["id"],
        "category": "3d_storytelling",
        "palette": spec["palette"],
        "prompt": spec["prompt"],
        "response": assistant_reply,
    }


STORYTELLING_SPECS = [
    {
        "id": "story_horology_obsidian",
        "palette": "obsidian_copper",
        "scene_rig": "horology",
        "brand": "CHRONOS ATELIER",
        "subtitle": "Calibre IX Tourbillon",
        "nav_meta": "GENEVA · 28,800 VPH",
        "cta": "Reserve Allocation",
        "kicker": "EDITION 09 — HAND-FINISHED TITANIUM & MOLTEN COPPER",
        "hero_line1": "SCULPTED IN",
        "hero_em": "Gravity & Brass",
        "hero_sub": "An interactive 3D horological narrative exploring a floating coaxial escapement engineered to 0.002mm tolerances.",
        "finale_title": "Commission Your Numbered Calibre.",
        "finale_cta": "Book Private Viewing",
        "scene_desc": "Multi-axis metallic tourbillon ring assembly with 12 precision hour markers, octahedral balance core, wireframe halo, and three-point warm copper/obsidian lighting.",
        "prompt": "Design a luxury 3D storytelling website for a Swiss mechanical watch brand called Chronos Atelier. Use Three.js for an interactive 3D timepiece mechanism that responds to scroll via GSAP ScrollTrigger, with a dark obsidian and molten copper color scheme—no generic purple gradients.",
        "chapters": [
            {
                "tag": "ARCHITECTURE",
                "title": "Coaxial Titanium Cage",
                "body": "Each bridge is skeletonized from Grade-5 titanium and hand-beveled over forty hours to catch warm copper rim light from every scroll angle.",
                "stat_val": "0.42g",
                "stat_lbl": "Tourbillon Mass",
                "stat2_val": "312",
                "stat2_lbl": "Hand-Finished Parts",
            },
            {
                "tag": "CHRONOMETRY",
                "title": "Zero-Drift Balance Spring",
                "body": "Free-sprung silicon hairspring oscillates in vacuum-sealed silence, neutralizing positional error across six orientations.",
                "stat_val": "±0.8s",
                "stat_lbl": "Daily Variance",
                "stat2_val": "96h",
                "stat2_lbl": "Power Reserve",
            },
            {
                "tag": "MATERIALITY",
                "title": "Brushed Obsidian Dial",
                "body": "Micro-textured volcanic lacquer absorbs 98.4% of stray glare while warm bronze indices float above the openworked gear train.",
                "stat_val": "18K",
                "stat_lbl": "Copper-Gold Alloy",
                "stat2_val": "24",
                "stat2_lbl": "Numbered Pieces",
            },
        ],
    },
    {
        "id": "story_architecture_terracotta",
        "palette": "terracotta_limestone",
        "scene_rig": "monolith",
        "brand": "SOLIS PAVILION",
        "subtitle": "Mediterranean Architectural Monograph",
        "nav_meta": "MALLORCA · 39.69° N",
        "cta": "Explore Monograph",
        "kicker": "ARCHITECTURAL STORYTELLING — LIMESTONE & TERRACOTTA",
        "hero_line1": "LIGHT CARVED",
        "hero_em": "Through Stone",
        "hero_sub": "A sun-drenched light-mode 3D spatial narrative studying cantilevered limestone monoliths, terracotta louvers, and coastal acoustics.",
        "finale_title": "Experience Architecture in Motion.",
        "finale_cta": "Download Dossier",
        "scene_desc": "Floating cantilevered architectural limestone and glass monolith cluster framed by a terracotta orbital arc under warm Mediterranean daylight.",
        "prompt": "Build a light-mode 3D storytelling website for an architectural pavilion studio called Solis Pavilion. Use a Mediterranean terracotta and warm limestone palette, Three.js floating architectural monoliths, and smooth GSAP ScrollTrigger camera choreography.",
        "chapters": [
            {
                "tag": "PROPORTION",
                "title": "Cantilevered Limestone",
                "body": "Quarry-cut Marés limestone slabs hover in deliberate tension, channeling coastal wind across shaded interior courtyards.",
                "stat_val": "14.2m",
                "stat_lbl": "Unsupported Span",
                "stat2_val": "100%",
                "stat2_lbl": "Local Quarry Stone",
            },
            {
                "tag": "SOLAR PATH",
                "title": "Terracotta Shadow Play",
                "body": "Perforated clay screens rotate imperceptibly with the solstice angle, painting shifting geometric bands across lime-plaster walls.",
                "stat_val": "-6.4°C",
                "stat_lbl": "Passive Cooling",
                "stat2_val": "11h",
                "stat2_lbl": "Natural Daylighting",
            },
            {
                "tag": "ACOUSTICS",
                "title": "Courtyard Resonance",
                "body": "A sunken reflecting basin softens afternoon heat while amplifying the quiet cadence of wind and water.",
                "stat_val": "28dB",
                "stat_lbl": "Ambient Floor",
                "stat2_val": "420m²",
                "stat2_lbl": "Pavilion Footprint",
            },
        ],
    },
    {
        "id": "story_abyssal_expedition",
        "palette": "abyssal_biolum",
        "scene_rig": "sculpture",
        "brand": "PELAGIC IX",
        "subtitle": "Hadal Trench Expedition",
        "nav_meta": "DEPTH 10,920M · LIVE TELEMETRY",
        "cta": "Join Descent",
        "kicker": "DEEP-SEA INTERACTIVE STORY — MARIANA TRENCH",
        "hero_line1": "DESCEND INTO",
        "hero_em": "Living Darkness",
        "hero_sub": "Journey through five oceanic zones where sunlight vanishes and bioluminescent organisms paint the abyss in electric cyan and coral.",
        "finale_title": "Protect the Unmapped Deep.",
        "finale_cta": "Explore Mission Data",
        "scene_desc": "Iridescent clearcoat Three.js torus-knot organism suspended in a wireframe bathysphere cage with bioluminescent teal/coral point lights and drifting marine snow particles.",
        "prompt": "Create an immersive 3D storytelling site for a deep-sea ocean expedition called Pelagic IX. Use an abyssal bioluminescent color palette (deep midnight navy, electric teal, coral), Three.js 3D sculpture and marine snow particles, and GSAP ScrollTrigger.",
        "chapters": [
            {
                "tag": "TWILIGHT ZONE · 800M",
                "title": "Where Sunlight Fractures",
                "body": "Blue wavelengths thin to a whisper while siphonophores drift through vertical thermal currents in silent synchronized ribbons.",
                "stat_val": "80 atm",
                "stat_lbl": "Hydrostatic Load",
                "stat2_val": "4.2°C",
                "stat2_lbl": "Water Temp",
            },
            {
                "tag": "MIDNIGHT ZONE · 3,800M",
                "title": "Bioluminescent Signals",
                "body": "Chemical light becomes language—pulses of 475nm cyan and rare crimson flares coordinate predation and camouflage.",
                "stat_val": "475nm",
                "stat_lbl": "Peak Emission",
                "stat2_val": "76%",
                "stat2_lbl": "Luminous Species",
            },
            {
                "tag": "HADAL FLOOR · 10,920M",
                "title": "Hydrothermal Oases",
                "body": "Superheated mineral plumes sustain chemosynthetic ecosystems completely independent of the sun.",
                "stat_val": "1,086",
                "stat_lbl": "Bar Pressure",
                "stat2_val": "380°C",
                "stat2_lbl": "Vent Plume",
            },
        ],
    },
    {
        "id": "story_dune_aerospace",
        "palette": "dune_ochre",
        "scene_rig": "horology",
        "brand": "HELIOS ORBITAL",
        "subtitle": "Solar Sail Interplanetary Craft",
        "nav_meta": "APOAPSIS · 1.52 AU",
        "cta": "Inspect Telemetry",
        "kicker": "AEROSPACE STORYTELLING — PHOTONIC PROPULSION",
        "hero_line1": "SAILING ON",
        "hero_em": "Pure Starlight",
        "hero_sub": "A scroll-choreographed 3D mission briefing for an ultra-thin photonic sail navigating between Earth and Mars on solar radiation pressure.",
        "finale_title": "Next Launch Window: Q4.",
        "finale_cta": "Request Mission Brief",
        "scene_desc": "Gyroscopic orbital ring assembly with solar-flare amber key light and atmospheric teal fill light suspended in deep ochre space.",
        "prompt": "Build a cinematic 3D storytelling website for an aerospace company called Helios Orbital launching a solar-sail spacecraft. Use Dune Ochre and Solar Flare orange with muted teal accents, Three.js gyroscope rings, and GSAP scroll animations.",
        "chapters": [
            {
                "tag": "DEPLOYMENT",
                "title": "Four-Micron Kapton Membrane",
                "body": "Unfurling from a shoebox bus to 1,400 square meters of reflective gold-coated film without a single drop of chemical propellant.",
                "stat_val": "4.0μm",
                "stat_lbl": "Membrane Gauge",
                "stat2_val": "1,400m²",
                "stat2_lbl": "Sail Aperture",
            },
            {
                "tag": "GUIDANCE",
                "title": "Electrochromic Attitude Control",
                "body": "Liquid-crystal trim panels shift reflectivity in milliseconds, steering the craft purely by tilting photon momentum.",
                "stat_val": "0.00kg",
                "stat_lbl": "Reaction Fuel",
                "stat2_val": "12ms",
                "stat2_lbl": "Trim Response",
            },
            {
                "tag": "TRAJECTORY",
                "title": "Continuous Acceleration",
                "body": "Gentle radiation pressure compounds 24 hours a day, surpassing chemical transfer velocities across deep-space corridors.",
                "stat_val": "18.4km/s",
                "stat_lbl": "Cruise Delta-V",
                "stat2_val": "680d",
                "stat2_lbl": "Endurance",
            },
        ],
    },
    {
        "id": "story_emerald_fragrance",
        "palette": "emerald_brass",
        "scene_rig": "monolith",
        "brand": "VERDANT NOIR",
        "subtitle": "Botanical Extrait de Parfum",
        "nav_meta": "GRASSE · COLD MACERATION",
        "cta": "Discover Scent",
        "kicker": "OLFACTORY STORYTELLING — EMERALD & ANTIQUE BRASS",
        "hero_line1": "BOTANICAL",
        "hero_em": "Alchemy in Glass",
        "hero_sub": "Step inside a glass conservatory at dusk—vetiver root, crushed cypress needle, and smoked bergamot distilled into sculptural form.",
        "finale_title": "Acquire the Autumn Harvest.",
        "finale_cta": "Order Discovery Set",
        "scene_desc": "Refractive physical glass flacon monoliths paired with brushed antique brass beams and emerald conservatory lighting.",
        "prompt": "Design a luxury fragrance storytelling website for Verdant Noir using an Emerald Conservatory & Antique Brass color palette, Three.js refractive glass monoliths, and GSAP ScrollTrigger chapter transitions.",
        "chapters": [
            {
                "tag": "TOP ACCORD",
                "title": "Crushed Cypress & Calabrian Bergamot",
                "body": "Cold-pressed green citrus bursts cleanly against rain-soaked cedar bark collected at dawn in southern France.",
                "stat_val": "32%",
                "stat_lbl": "Extrait Oil",
                "stat2_val": "14",
                "stat2_lbl": "Raw Botanicals",
            },
            {
                "tag": "HEART ACCORD",
                "title": "Nocturnal Fig & Orris Butter",
                "body": "Aged three years in linen sacks, Florentine iris rhizomes impart a velvety, architectural powderiness.",
                "stat_val": "36mo",
                "stat_lbl": "Orris Maturation",
                "stat2_val": "100%",
                "stat2_lbl": "Traceable Origin",
            },
            {
                "tag": "BASE ACCORD",
                "title": "Smoked Haitian Vetiver",
                "body": "Deep earthy roots anchor the composition for fourteen hours on skin, leaving a warm brass-and-moss trail.",
                "stat_val": "14h+",
                "stat_lbl": "Skin Longevity",
                "stat2_val": "500",
                "stat2_lbl": "Numbered Flacons",
            },
        ],
    },
]
