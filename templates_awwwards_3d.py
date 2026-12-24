"""Six distilled Awwwards-caliber 3D/WebGL/Storytelling templates inspired by:
- Igloo Inc. (crystalline 3D spatial world + frosted telemetry HUD)
- Lando Norris (volt-lime/carbon 3D helmet/visor hero + high-velocity GSAP)
- KPR Verse (cyber-editorial multi-act narrative + coordinate HUD)
- MANA Yerba Mate (vibrant scroll-triggered full-page color morphing + 3D vessel)
- BeachHack (electric cobalt + flamingo pink GLSL ocean wave shader)
- Yugaantar (celestial navy + starlight ice 3D astrolabe fest)
"""


def build_awwwards_3d_templates() -> list[dict]:
    examples = []

    # 1. IGLOO INC. INSPIRED — Crystalline 3D Spatial World & Frosted Telemetry HUD
    igloo_html = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>GLACIER LABS — Interactive 3D Crystalline Spatial World</title>
  <link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=Space+Grotesk:wght@400;500;700&display=swap" rel="stylesheet" />
  <style>
    :root {
      --bg: #070D14;
      --ice: #DCE9F5;
      --frost: rgba(220, 233, 245, 0.08);
      --accent: #7CC4FA;
      --muted: #7C92A8;
      --border: rgba(190, 220, 245, 0.18);
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      background: var(--bg);
      color: var(--ice);
      font-family: 'Space Grotesk', sans-serif;
      overflow-x: hidden;
    }
    #ice-canvas {
      position: fixed;
      inset: 0;
      width: 100vw;
      height: 100vh;
      z-index: 0;
      cursor: grab;
    }
    #ice-canvas:active { cursor: grabbing; }
    .hud-frame {
      position: fixed;
      inset: 1.25rem;
      border: 1px solid var(--border);
      pointer-events: none;
      z-index: 20;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      padding: 1.25rem 1.5rem;
    }
    .hud-row {
      display: flex;
      justify-content: space-between;
      align-items: center;
      font-family: 'IBM Plex Mono', monospace;
      font-size: 0.72rem;
      letter-spacing: 0.14em;
      text-transform: uppercase;
      color: var(--muted);
    }
    .hud-pill {
      pointer-events: auto;
      padding: 0.45rem 0.9rem;
      border: 1px solid var(--border);
      background: var(--frost);
      backdrop-filter: blur(12px);
      color: var(--ice);
      cursor: pointer;
    }
    .hud-pill:hover { border-color: var(--accent); color: var(--accent); }
    main { position: relative; z-index: 10; pointer-events: none; }
    .zone {
      min-height: 100vh;
      display: flex;
      align-items: center;
      padding: 6rem clamp(2rem, 8vw, 7rem);
    }
    .zone:nth-child(even) { justify-content: flex-end; }
    .frost-panel {
      pointer-events: auto;
      width: min(460px, 100%);
      padding: 2.2rem;
      background: rgba(10, 19, 30, 0.56);
      border: 1px solid var(--border);
      backdrop-filter: blur(20px);
    }
    .coord {
      font-family: 'IBM Plex Mono', monospace;
      font-size: 0.7rem;
      color: var(--accent);
      letter-spacing: 0.16em;
      margin-bottom: 0.8rem;
      display: block;
    }
    .frost-panel h1, .frost-panel h2 {
      font-size: clamp(2rem, 4.4vw, 3.6rem);
      line-height: 0.98;
      letter-spacing: -0.03em;
      margin-bottom: 1rem;
    }
    .frost-panel p { color: var(--muted); line-height: 1.65; font-size: 0.95rem; }
  </style>
  <script type="importmap">
    { "imports": { "three": "https://unpkg.com/three@0.170.0/build/three.module.js" } }
  </script>
</head>
<body>
  <canvas id="ice-canvas"></canvas>

  <div class="hud-frame">
    <div class="hud-row">
      <span>GLACIER // SPATIAL ENGINE v4.2</span>
      <span id="telemetry">CAM [0.00, 0.40, 7.20] · DRAG TO ORBIT</span>
      <button class="hud-pill" id="shatter-btn">PULSE SHARDS</button>
    </div>
    <div class="hud-row">
      <span>ICE MONOLITH · REFRACTIVE WEBGL</span>
      <span>SCROLL DEPTH FLIGHT ↓</span>
    </div>
  </div>

  <main>
    <section class="zone">
      <div class="frost-panel">
        <span class="coord">SECTOR 01 // 64.1466° N</span>
        <h1>Crystalline<br />Spatial Craft.</h1>
        <p>Drag anywhere in the viewport to orbit the suspended glacier monolith, or scroll to fly through suspended refractive crystal shards at 60fps.</p>
      </div>
    </section>
    <section class="zone">
      <div class="frost-panel">
        <span class="coord">SECTOR 02 // REFRACTION INDEX 1.31</span>
        <h2>Tactile WebGL<br />Interactions.</h2>
        <p>Physical transmission shaders bend arctic rim lighting across faceted icosahedrons while GSAP scrubs camera elevation and shard dispersion.</p>
      </div>
    </section>
    <section class="zone">
      <div class="frost-panel">
        <span class="coord">SECTOR 03 // ZERO-LATENCY HUD</span>
        <h2>Precision<br />Architecture.</h2>
        <p>Every micro-interaction pairs crisp monospace telemetry with physical inertia—built for flagship product worlds and interactive brand spaces.</p>
      </div>
    </section>
  </main>

  <script src="https://cdn.jsdelivr.net/npm/lenis@1.1.18/dist/lenis.min.js"></script>
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.12.7/dist/gsap.min.js"></script>
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.12.7/dist/ScrollTrigger.min.js"></script>
  <script type="module">
    import * as THREE from 'three';

    const lenis = new Lenis({ duration: 1.25, smoothWheel: true });
    lenis.on('scroll', ScrollTrigger.update);
    gsap.ticker.add((time) => lenis.raf(time * 1000));
    gsap.ticker.lagSmoothing(0);

    const canvas = document.getElementById('ice-canvas');
    const renderer = new THREE.WebGLRenderer({ canvas, antialias: true });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.setSize(window.innerWidth, window.innerHeight);
    renderer.toneMapping = THREE.ACESFilmicToneMapping;

    const scene = new THREE.Scene();
    scene.background = new THREE.Color(0x070d14);
    scene.fog = new THREE.FogExp2(0x070d14, 0.065);

    const camera = new THREE.PerspectiveCamera(42, window.innerWidth / window.innerHeight, 0.1, 100);
    camera.position.set(0, 0.4, 7.2);

    scene.add(new THREE.AmbientLight(0xa8d0f0, 0.65));
    const key = new THREE.DirectionalLight(0xe6f4ff, 3.2);
    key.position.set(5, 8, 6);
    const rim = new THREE.PointLight(0x52b6ff, 5.0, 22);
    rim.position.set(-5, -2, 3);
    const back = new THREE.PointLight(0xffffff, 2.8, 18);
    back.position.set(0, 4, -6);
    scene.add(key, rim, back);

    const cluster = new THREE.Group();
    scene.add(cluster);

    const iceMat = new THREE.MeshPhysicalMaterial({
      color: 0xd8eeff, metalness: 0.08, roughness: 0.09,
      transmission: 0.78, thickness: 1.8, ior: 1.31,
      clearcoat: 1.0, clearcoatRoughness: 0.06, flatShading: true
    });
    const wireMat = new THREE.MeshBasicMaterial({ color: 0x7cc4fa, wireframe: true, transparent: true, opacity: 0.16 });

    const monolith = new THREE.Mesh(new THREE.OctahedronGeometry(1.65, 1), iceMat);
    monolith.scale.set(0.85, 1.55, 0.85);
    const cage = new THREE.Mesh(new THREE.OctahedronGeometry(1.9, 1), wireMat);
    cage.scale.set(0.95, 1.68, 0.95);
    cluster.add(monolith, cage);

    // Floating ice shards
    const shards = [];
    for (let i = 0; i < 24; i++) {
      const s = new THREE.Mesh(new THREE.TetrahedronGeometry(0.18 + Math.random() * 0.25, 0), iceMat);
      const angle = (i / 24) * Math.PI * 2;
      const rad = 2.4 + Math.random() * 1.6;
      s.position.set(Math.cos(angle) * rad, (Math.random() - 0.5) * 3.4, Math.sin(angle) * rad);
      s.userData = { base: s.position.clone(), speed: 0.4 + Math.random() * 0.8 };
      cluster.add(s);
      shards.push(s);
    }

    // Drag-to-orbit interaction
    let isDragging = false, lastX = 0, lastY = 0, rotX = 0, rotY = 0, targetRotX = 0, targetRotY = 0;
    canvas.addEventListener('pointerdown', (e) => { isDragging = true; lastX = e.clientX; lastY = e.clientY; });
    window.addEventListener('pointerup', () => { isDragging = false; });
    window.addEventListener('pointermove', (e) => {
      if (!isDragging) return;
      targetRotY += (e.clientX - lastX) * 0.006;
      targetRotX += (e.clientY - lastY) * 0.004;
      lastX = e.clientX; lastY = e.clientY;
    });

    document.getElementById('shatter-btn').addEventListener('click', () => {
      shards.forEach((s) => {
        gsap.to(s.position, {
          x: s.userData.base.x * 1.45, y: s.userData.base.y * 1.45, z: s.userData.base.z * 1.45,
          duration: 0.6, ease: 'power3.out', yoyo: true, repeat: 1
        });
      });
    });

    gsap.registerPlugin(ScrollTrigger);
    const tl = gsap.timeline({ scrollTrigger: { trigger: 'main', start: 'top top', end: 'bottom bottom', scrub: 1.2 } });
    tl.to(camera.position, { x: 1.9, y: -0.6, z: 4.8, duration: 1 })
      .to(camera.position, { x: -1.6, y: 1.2, z: 5.4, duration: 1 });

    const telemetry = document.getElementById('telemetry');
    const clock = new THREE.Clock();
    function animate() {
      requestAnimationFrame(animate);
      const t = clock.getElapsedTime();
      rotX += (targetRotX - rotX) * 0.06;
      rotY += (targetRotY - rotY) * 0.06;
      cluster.rotation.y = t * 0.14 + rotY;
      cluster.rotation.x = rotX;
      shards.forEach((s, i) => {
        s.rotation.x = t * s.userData.speed;
        s.rotation.y = t * s.userData.speed * 0.7;
        s.position.y = s.userData.base.y + Math.sin(t + i) * 0.12;
      });
      camera.lookAt(0, 0, 0);
      telemetry.textContent = `CAM [${camera.position.x.toFixed(2)}, ${camera.position.y.toFixed(2)}, ${camera.position.z.toFixed(2)}] · DRAG TO ORBIT`;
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

    examples.append({
        "id": "aww_igloo_ice_world",
        "category": "awwwards_3d_spatial",
        "palette": "igloo_glacial",
        "prompt": "Build an interactive 3D WebGL spatial website inspired by Igloo Inc. with a frosted crystalline ice monolith, floating refractive shards, drag-to-orbit camera, a brutalist monospace telemetry HUD, and Lenis + GSAP scroll depth flight.",
        "response": (
            "### Art Direction — Glacier Spatial Engine (Igloo-Style WebGL)\n"
            "- **Palette (Glacial Quartz & Deep Arctic):** `--bg: #070D14`, `--ice: #DCE9F5`, `--accent: #7CC4FA`, `--muted: #7C92A8`\n"
            "- **Typography:** `Space Grotesk` + `IBM Plex Mono` live coordinate HUD.\n"
            "- **3D Interactions:** Refractive `MeshPhysicalMaterial` (`ior: 1.31`, `transmission: 0.78`) faceted monolith + 24 orbiting ice shards with click-drag orbital physics and a live shard-pulse trigger.\n"
            "- **GSAP + Lenis Choreography:** Lenis smooth scroll synced with `gsap.ticker` driving a scrubbed 3D camera flight.\n\n"
            f"```html\n{igloo_html}\n```"
        ),
    })

    # 2. LANDO NORRIS INSPIRED — Volt-Lime / Carbon 3D Visor Hero & High-Velocity GSAP
    lando_html = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>APEX 04 — Motorsport 3D Hero & Kinetic Telemetry</title>
  <link href="https://fonts.googleapis.com/css2?family=Archivo+Black&family=IBM+Plex+Mono:wght@500&family=Space+Grotesk:wght@400;500;700&display=swap" rel="stylesheet" />
  <style>
    :root {
      --bg: #0B0D06;
      --surface: #14180B;
      --volt: #D2FF00;
      --ink: #F5F7EE;
      --muted: #8E967E;
      --border: rgba(210, 255, 0, 0.22);
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body { background: var(--bg); color: var(--ink); font-family: 'Space Grotesk', sans-serif; overflow-x: hidden; }
    #visor-canvas { position: fixed; inset: 0; width: 100vw; height: 100vh; z-index: 0; pointer-events: none; }
    .speed-stripe {
      position: fixed; top: 0; right: 12vw; width: 2px; height: 100vh;
      background: linear-gradient(180deg, transparent, var(--volt), transparent);
      opacity: 0.28; z-index: 1; pointer-events: none;
    }
    header {
      position: fixed; top: 0; left: 0; right: 0; z-index: 30;
      display: flex; justify-content: space-between; align-items: center;
      padding: 1.4rem clamp(1.5rem, 5vw, 4rem);
      border-bottom: 1px solid var(--border);
      background: rgba(11, 13, 6, 0.72); backdrop-filter: blur(12px);
    }
    .num-badge {
      font-family: 'Archivo Black', sans-serif; font-size: 1.15rem;
      background: var(--volt); color: #0B0D06; padding: 0.35rem 0.75rem;
      transform: skewX(-12deg);
    }
    .nav-tag { font-family: 'IBM Plex Mono', monospace; font-size: 0.75rem; color: var(--volt); letter-spacing: 0.14em; }
    main { position: relative; z-index: 10; }
    .hero {
      min-height: 100vh; display: grid; align-content: end;
      padding: 8rem clamp(1.5rem, 5vw, 4.5rem) 4rem;
    }
    .hero-tag { font-family: 'IBM Plex Mono', monospace; font-size: 0.78rem; color: var(--volt); letter-spacing: 0.2em; margin-bottom: 1rem; }
    .hero h1 {
      font-family: 'Archivo Black', sans-serif;
      font-size: clamp(3.6rem, 11vw, 9.8rem);
      line-height: 0.86; letter-spacing: -0.04em; text-transform: uppercase;
    }
    .hero h1 span { color: var(--volt); display: block; }
    .telemetry-strip {
      margin-top: 3rem; display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
      gap: 1rem; border-top: 1px solid var(--border); padding-top: 1.6rem;
    }
    .t-box strong { display: block; font-family: 'Archivo Black', sans-serif; font-size: 2.2rem; color: var(--volt); }
    .t-box span { font-family: 'IBM Plex Mono', monospace; font-size: 0.72rem; color: var(--muted); text-transform: uppercase; letter-spacing: 0.12em; }
    .split-section {
      min-height: 90vh; display: grid; align-items: center;
      padding: 5rem clamp(1.5rem, 5vw, 4.5rem);
    }
    .race-card {
      max-width: 540px; padding: 2.5rem;
      background: rgba(20, 24, 11, 0.84); border: 1px solid var(--border);
      border-left: 4px solid var(--volt); backdrop-filter: blur(14px);
    }
    .race-card h2 { font-family: 'Archivo Black', sans-serif; font-size: clamp(2rem, 4vw, 3.2rem); line-height: 0.96; text-transform: uppercase; margin-bottom: 1rem; }
    .race-card p { color: var(--muted); line-height: 1.65; }
  </style>
  <script type="importmap">
    { "imports": { "three": "https://unpkg.com/three@0.170.0/build/three.module.js" } }
  </script>
</head>
<body>
  <canvas id="visor-canvas"></canvas>
  <div class="speed-stripe"></div>
  <header>
    <div class="num-badge">APEX // 04</div>
    <div class="nav-tag">SEASON 2026 · LIVE TELEMETRY</div>
  </header>
  <main>
    <section class="hero">
      <div class="hero-tag">CARBON FIBER · VOLT LIME · 342 KM/H</div>
      <h1>BUILT FOR<span>FULL SEND.</span></h1>
      <div class="telemetry-strip">
        <div class="t-box"><strong>342</strong><span>Top Speed km/h</span></div>
        <div class="t-box"><strong>5.4G</strong><span>Peak Lateral Load</span></div>
        <div class="t-box"><strong>0.08s</strong><span>Shift Response</span></div>
        <div class="t-box"><strong>#04</strong><span>Grid Identity</span></div>
      </div>
    </section>
    <section class="split-section">
      <div class="race-card">
        <h2>Iridescent Aero Visor.</h2>
        <p>Scroll scrubs the 3D carbon-and-volt helmet shell through wind-tunnel camera angles while reflective chrome aero rings accelerate on pointer tilt.</p>
      </div>
    </section>
  </main>

  <script src="https://cdn.jsdelivr.net/npm/lenis@1.1.18/dist/lenis.min.js"></script>
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.12.7/dist/gsap.min.js"></script>
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.12.7/dist/ScrollTrigger.min.js"></script>
  <script type="module">
    import * as THREE from 'three';

    const lenis = new Lenis({ duration: 1.1 });
    lenis.on('scroll', ScrollTrigger.update);
    gsap.ticker.add((t) => lenis.raf(t * 1000));
    gsap.ticker.lagSmoothing(0);

    const canvas = document.getElementById('visor-canvas');
    const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.setSize(window.innerWidth, window.innerHeight);
    renderer.toneMapping = THREE.ACESFilmicToneMapping;

    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(40, window.innerWidth / window.innerHeight, 0.1, 100);
    camera.position.set(0.8, 0.2, 6.2);

    scene.add(new THREE.AmbientLight(0xffffff, 0.45));
    const voltLight = new THREE.PointLight(0xd2ff00, 6.5, 22);
    voltLight.position.set(4, 3, 4);
    const whiteRim = new THREE.DirectionalLight(0xffffff, 2.4);
    whiteRim.position.set(-5, 5, -3);
    scene.add(voltLight, whiteRim);

    const heroRig = new THREE.Group();
    scene.add(heroRig);

    const carbonMat = new THREE.MeshPhysicalMaterial({ color: 0x151810, metalness: 0.78, roughness: 0.25, clearcoat: 1.0 });
    const visorMat = new THREE.MeshPhysicalMaterial({ color: 0xd2ff00, metalness: 0.95, roughness: 0.08, emissive: 0x455500, emissiveIntensity: 0.35 });

    const shell = new THREE.Mesh(new THREE.SphereGeometry(1.55, 48, 48), carbonMat);
    shell.scale.set(1.08, 0.96, 1.18);
    const visor = new THREE.Mesh(new THREE.CylinderGeometry(1.62, 1.62, 0.56, 48, 1, true, -0.95, 1.9), visorMat);
    visor.position.set(0, 0.1, 0.06);
    const aeroRing = new THREE.Mesh(new THREE.TorusGeometry(2.35, 0.04, 24, 120), visorMat);
    aeroRing.rotation.x = Math.PI * 0.42;
    heroRig.add(shell, visor, aeroRing);

    const mouse = { x: 0, y: 0, tx: 0, ty: 0 };
    window.addEventListener('pointermove', (e) => {
      mouse.tx = (e.clientX / window.innerWidth - 0.5) * 2;
      mouse.ty = (e.clientY / window.innerHeight - 0.5) * 2;
    });

    gsap.registerPlugin(ScrollTrigger);
    gsap.from('.hero h1, .hero-tag, .t-box', { y: 45, opacity: 0, stagger: 0.09, duration: 0.95, ease: 'power4.out' });
    gsap.timeline({ scrollTrigger: { trigger: 'main', start: 'top top', end: 'bottom bottom', scrub: 1.1 } })
      .to(heroRig.rotation, { y: Math.PI * 1.4, z: 0.18, duration: 1 })
      .to(camera.position, { x: -1.6, y: 0.8, z: 4.9, duration: 1 }, 0);

    const clock = new THREE.Clock();
    function tick() {
      requestAnimationFrame(tick);
      const t = clock.getElapsedTime();
      mouse.x += (mouse.tx - mouse.x) * 0.07;
      mouse.y += (mouse.ty - mouse.y) * 0.07;
      heroRig.position.x = 1.2 + mouse.x * 0.35;
      heroRig.position.y = -mouse.y * 0.25;
      aeroRing.rotation.z = t * 0.55;
      camera.lookAt(0.4, 0, 0);
      renderer.render(scene, camera);
    }
    tick();

    window.addEventListener('resize', () => {
      camera.aspect = window.innerWidth / window.innerHeight;
      camera.updateProjectionMatrix();
      renderer.setSize(window.innerWidth, window.innerHeight);
    });
  </script>
</body>
</html>"""

    examples.append({
        "id": "aww_lando_3d_hero",
        "category": "awwwards_3d_hero",
        "palette": "lando_volt_carbon",
        "prompt": "Create a high-energy motorsport driver flagship inspired by landonorris.com with a volt acid-lime (#D2FF00) and carbon-black color scheme, an interactive 3D Three.js helmet/visor hero sculpture, oversized Archivo Black typography, and Lenis + GSAP ScrollTrigger animations.",
        "response": (
            "### Art Direction — Apex 04 (Lando-Style 3D Hero)\n"
            "- **Palette (Carbon & Volt Lime):** `--bg: #0B0D06`, `--surface: #14180B`, `--volt: #D2FF00`, `--ink: #F5F7EE`, `--muted: #8E967E`\n"
            "- **Typography:** `Archivo Black` oversized display + `IBM Plex Mono` telemetry readouts.\n"
            "- **3D Hero:** Interactive Three.js metallic-carbon shell with a mirror-volt visor arc and spinning aero ring.\n"
            "- **GSAP + Lenis:** High-velocity `power4.out` entrance and scroll-scrubbed wind-tunnel camera sweep.\n\n"
            f"```html\n{lando_html}\n```"
        ),
    })

    # 3. MANA YERBA MATE INSPIRED — Vibrant Scroll-Morphing Color Explosion + 3D Vessel
    mana_html = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>SOLA BOTANICA — Scroll-Morphing Color & 3D Beverage Storytelling</title>
  <link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,700;9..144,900&family=Plus+Jakarta+Sans:wght@500;700&display=swap" rel="stylesheet" />
  <style>
    :root {
      --bg: #FEF7E6;
      --ink: #0E0E0E;
      --accent: #2B3D73;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      background: var(--bg);
      color: var(--ink);
      font-family: 'Plus Jakarta Sans', sans-serif;
      overflow-x: hidden;
      transition: color 0.4s ease;
    }
    #can-stage { position: fixed; inset: 0; width: 100vw; height: 100vh; z-index: 1; pointer-events: none; }
    main { position: relative; z-index: 10; }
    .flavor {
      min-height: 100vh;
      display: grid;
      align-items: center;
      padding: 5rem clamp(1.5rem, 6vw, 5.5rem);
    }
    .flavor-box { max-width: 520px; }
    .flavor:nth-child(even) .flavor-box { margin-left: auto; }
    .pill {
      display: inline-block;
      padding: 0.45rem 1rem;
      border-radius: 999px;
      border: 2px solid currentColor;
      font-size: 0.78rem;
      font-weight: 700;
      letter-spacing: 0.1em;
      text-transform: uppercase;
      margin-bottom: 1.2rem;
    }
    .flavor h1, .flavor h2 {
      font-family: 'Fraunces', serif;
      font-size: clamp(3rem, 7.5vw, 6.4rem);
      line-height: 0.92;
      letter-spacing: -0.03em;
      margin-bottom: 1.2rem;
    }
    .flavor p { font-size: 1.12rem; line-height: 1.6; max-width: 42ch; opacity: 0.85; }
  </style>
  <script type="importmap">
    { "imports": { "three": "https://unpkg.com/three@0.170.0/build/three.module.js" } }
  </script>
</head>
<body>
  <canvas id="can-stage"></canvas>
  <main>
    <section class="flavor" data-bg="#FEF7E6" data-ink="#0E0E0E" data-can="#2B3D73">
      <div class="flavor-box">
        <span class="pill">01 · WILD YERBA MATE</span>
        <h1>Botanical<br />Energy.</h1>
        <p>Scroll down to watch the entire color universe and 3D brushed-aluminum vessel morph seamlessly across four vibrant botanical infusions.</p>
      </div>
    </section>
    <section class="flavor" data-bg="#D8F36A" data-ink="#11220B" data-can="#1A6B3C">
      <div class="flavor-box">
        <span class="pill">02 · YUZU & LIME LEAF</span>
        <h2>Electric<br />Citrus Pop.</h2>
        <p>Cold-steeped organic mate meets bright Japanese yuzu zest—paired with bouncy GSAP back-out choreography and crisp lime energy.</p>
      </div>
    </section>
    <section class="flavor" data-bg="#FF5938" data-ink="#FFF6EC" data-can="#FFD166">
      <div class="flavor-box">
        <span class="pill">03 · BLOOD ORANGE HIBISCUS</span>
        <h2>Solar<br />Infusion.</h2>
        <p>Sun-ripened blood orange and ruby hibiscus petals deliver zero-crash focus in an unapologetically vibrant crimson-coral world.</p>
      </div>
    </section>
    <section class="flavor" data-bg="#2B3D73" data-ink="#FEF7E6" data-can="#FF5938">
      <div class="flavor-box">
        <span class="pill">04 · BLUEBERRY CARDAMOM</span>
        <h2>Midnight<br />Botanical.</h2>
        <p>Wild boreal blueberry and crushed green cardamom finish with velvety spice against deep Quebec twilight cobalt.</p>
      </div>
    </section>
  </main>

  <script src="https://cdn.jsdelivr.net/npm/lenis@1.1.18/dist/lenis.min.js"></script>
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.12.7/dist/gsap.min.js"></script>
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.12.7/dist/ScrollTrigger.min.js"></script>
  <script type="module">
    import * as THREE from 'three';

    const lenis = new Lenis({ duration: 1.15 });
    lenis.on('scroll', ScrollTrigger.update);
    gsap.ticker.add((t) => lenis.raf(t * 1000));
    gsap.ticker.lagSmoothing(0);

    const canvas = document.getElementById('can-stage');
    const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.setSize(window.innerWidth, window.innerHeight);

    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(40, window.innerWidth / window.innerHeight, 0.1, 100);
    camera.position.set(0, 0, 6.5);

    scene.add(new THREE.AmbientLight(0xffffff, 0.9));
    const key = new THREE.DirectionalLight(0xffffff, 2.4);
    key.position.set(4, 6, 5);
    const fill = new THREE.PointLight(0xffd166, 2.8, 18);
    fill.position.set(-4, -2, 4);
    scene.add(key, fill);

    const vessel = new THREE.Group();
    const bodyMat = new THREE.MeshPhysicalMaterial({ color: 0x2b3d73, metalness: 0.45, roughness: 0.22, clearcoat: 0.8 });
    const lidMat = new THREE.MeshStandardMaterial({ color: 0xe6e8ec, metalness: 0.92, roughness: 0.18 });
    const canBody = new THREE.Mesh(new THREE.CylinderGeometry(0.95, 0.95, 2.85, 48), bodyMat);
    const canTop = new THREE.Mesh(new THREE.CylinderGeometry(0.82, 0.95, 0.25, 48), lidMat);
    canTop.position.y = 1.55;
    const canBot = new THREE.Mesh(new THREE.CylinderGeometry(0.95, 0.82, 0.2, 48), lidMat);
    canBot.position.y = -1.52;
    vessel.add(canBody, canTop, canBot);
    vessel.rotation.z = -0.22;
    scene.add(vessel);

    gsap.registerPlugin(ScrollTrigger);

    // Continuous 3D vessel choreography across scroll
    gsap.to(vessel.rotation, {
      y: Math.PI * 5, z: 0.22, ease: 'none',
      scrollTrigger: { trigger: 'main', start: 'top top', end: 'bottom bottom', scrub: 1 }
    });

    // Dynamic full-page color-theme + 3D can color morph per flavor chapter
    document.querySelectorAll('.flavor').forEach((sec) => {
      const box = sec.querySelector('.flavor-box');
      gsap.from(box, {
        y: 60, opacity: 0, duration: 0.85, ease: 'back.out(1.6)',
        scrollTrigger: { trigger: sec, start: 'top 72%', toggleActions: 'play none none reverse' }
      });
      ScrollTrigger.create({
        trigger: sec,
        start: 'top 55%',
        end: 'bottom 55%',
        onEnter: () => morphTheme(sec),
        onEnterBack: () => morphTheme(sec),
      });
    });

    function morphTheme(sec) {
      gsap.to(document.body, { backgroundColor: sec.dataset.bg, color: sec.dataset.ink, duration: 0.75, ease: 'power2.out' });
      const col = new THREE.Color(sec.dataset.can);
      gsap.to(bodyMat.color, { r: col.r, g: col.g, b: col.b, duration: 0.75, ease: 'power2.out' });
      gsap.fromTo(vessel.scale, { x: 0.9, y: 0.9, z: 0.9 }, { x: 1, y: 1, z: 1, duration: 0.65, ease: 'elastic.out(1, 0.45)' });
    }

    const clock = new THREE.Clock();
    function loop() {
      requestAnimationFrame(loop);
      vessel.position.y = Math.sin(clock.getElapsedTime() * 1.8) * 0.16;
      renderer.render(scene, camera);
    }
    loop();

    window.addEventListener('resize', () => {
      camera.aspect = window.innerWidth / window.innerHeight;
      camera.updateProjectionMatrix();
      renderer.setSize(window.innerWidth, window.innerHeight);
    });
  </script>
</body>
</html>"""

    examples.append({
        "id": "aww_mana_color_morph",
        "category": "awwwards_color_story",
        "palette": "mana_vibrant_morph",
        "prompt": "Design a vibrant beverage brand storytelling website inspired by MANA Yerba Mate where scrolling smoothly morphs the entire page color palette (warm oat cream, electric citrus lime, blood orange coral, twilight cobalt) while a 3D Three.js aluminum can rotates and bounces with GSAP physics.",
        "response": (
            "### Art Direction — Sola Botanica (MANA-Style Color Morphing)\n"
            "- **Multi-Chapter Dynamic Palette:** `#FEF7E6` (Warm Oat) → `#D8F36A` (Electric Citrus) → `#FF5938` (Blood Orange) → `#2B3D73` (Botanical Cobalt)\n"
            "- **Typography:** `Fraunces` expressive display serif + `Plus Jakarta Sans`.\n"
            "- **3D Hero:** Floating Three.js metallic beverage vessel whose PBR finish morphs in sync with each scroll chapter.\n"
            "- **GSAP + Lenis Choreography:** `ScrollTrigger` palette interpolation + `back.out(1.6)` card bounces + `elastic.out` vessel pop.\n\n"
            f"```html\n{mana_html}\n```"
        ),
    })

    # 4. KPR VERSE INSPIRED — Cyber-Editorial Multi-Act Narrative & Coordinate HUD
    kpr_html = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>KRONOS VERSE — Multi-Act Interactive Cyber Storytelling</title>
  <link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=Syne:wght@700;800&display=swap" rel="stylesheet" />
  <style>
    :root {
      --bg: #050507;
      --ink: #FFFFFF;
      --acid: #C0FB50;
      --holo: #8CA6FF;
      --muted: #888B99;
      --border: rgba(192, 251, 80, 0.25);
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body { background: var(--bg); color: var(--ink); font-family: 'IBM Plex Mono', monospace; overflow-x: hidden; }
    #verse-canvas { position: fixed; inset: 0; width: 100vw; height: 100vh; z-index: 0; pointer-events: none; }
    .hud-top {
      position: fixed; top: 0; left: 0; right: 0; z-index: 30;
      display: flex; justify-content: space-between; padding: 1.25rem 2rem;
      font-size: 0.74rem; letter-spacing: 0.16em; text-transform: uppercase;
      border-bottom: 1px solid var(--border); background: rgba(5, 5, 7, 0.7); backdrop-filter: blur(10px);
    }
    .status-dot { display: inline-block; width: 8px; height: 8px; background: var(--acid); margin-right: 0.6rem; }
    main { position: relative; z-index: 10; }
    .act {
      min-height: 100vh; display: flex; align-items: center;
      padding: 6rem clamp(1.5rem, 7vw, 6rem);
    }
    .act-card {
      max-width: 580px; padding: 2.4rem;
      border: 1px solid var(--border);
      background: rgba(10, 12, 16, 0.78);
      backdrop-filter: blur(16px);
      clip-path: polygon(0 0, calc(100% - 24px) 0, 100% 24px, 100% 100%, 24px 100%, 0 calc(100% - 24px));
    }
    .act-code { color: var(--acid); font-size: 0.76rem; letter-spacing: 0.18em; margin-bottom: 1rem; display: block; }
    .act h1, .act h2 {
      font-family: 'Syne', sans-serif;
      font-size: clamp(2.4rem, 5.8vw, 4.8rem);
      line-height: 0.94; letter-spacing: -0.03em; margin-bottom: 1.2rem;
    }
    .act h1 span, .act h2 span { color: var(--holo); }
    .act p { color: var(--muted); line-height: 1.75; font-size: 0.92rem; }
  </style>
  <script type="importmap">
    { "imports": { "three": "https://unpkg.com/three@0.170.0/build/three.module.js" } }
  </script>
</head>
<body>
  <canvas id="verse-canvas"></canvas>
  <div class="hud-top">
    <span><i class="status-dot"></i>ARCHIVE // KRONOS VERSE</span>
    <span id="act-hud">ACT 01 / ORIGIN</span>
  </div>
  <main>
    <section class="act" data-act="ACT 01 / ORIGIN">
      <div class="act-card">
        <span class="act-code">[TRANSMISSION 001 // SIGNAL LOCKED]</span>
        <h1>THE WORLD<br /><span>REWRITTEN.</span></h1>
        <p>A multi-act interactive story universe fusing chamfered cyber-editorial frames, real-time Three.js wireframe relics, and scrubbed GSAP chapter transitions.</p>
      </div>
    </section>
    <section class="act" data-act="ACT 02 / KEEPERS">
      <div class="act-card">
        <span class="act-code">[TRANSMISSION 002 // CITIZEN REGISTRY]</span>
        <h2>BUILT FOR<br /><span>STORYTELLERS.</span></h2>
        <p>Scroll drives the orbital relic from deep void into holographic focus as live HUD coordinates track narrative depth across every act.</p>
      </div>
    </section>
    <section class="act" data-act="ACT 03 / AWAKENING">
      <div class="act-card">
        <span class="act-code">[TRANSMISSION 003 // PROTOCOL OPEN]</span>
        <h2>ENTER THE<br /><span>NEW CITADEL.</span></h2>
        <p>Zero static templates. Every transition uses razor-sharp geometric clip paths and synchronized WebGL lighting shifts.</p>
      </div>
    </section>
  </main>

  <script src="https://cdn.jsdelivr.net/npm/lenis@1.1.18/dist/lenis.min.js"></script>
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.12.7/dist/gsap.min.js"></script>
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.12.7/dist/ScrollTrigger.min.js"></script>
  <script type="module">
    import * as THREE from 'three';

    const lenis = new Lenis({ duration: 1.2 });
    lenis.on('scroll', ScrollTrigger.update);
    gsap.ticker.add((t) => lenis.raf(t * 1000));
    gsap.ticker.lagSmoothing(0);

    const canvas = document.getElementById('verse-canvas');
    const renderer = new THREE.WebGLRenderer({ canvas, antialias: true });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.setSize(window.innerWidth, window.innerHeight);

    const scene = new THREE.Scene();
    scene.background = new THREE.Color(0x050507);
    const camera = new THREE.PerspectiveCamera(45, window.innerWidth / window.innerHeight, 0.1, 100);
    camera.position.set(0, 0, 6.8);

    const rig = new THREE.Group();
    const core = new THREE.Mesh(
      new THREE.IcosahedronGeometry(1.5, 1),
      new THREE.MeshBasicMaterial({ color: 0xc0fb50, wireframe: true })
    );
    const inner = new THREE.Mesh(
      new THREE.DodecahedronGeometry(0.95, 0),
      new THREE.MeshStandardMaterial({ color: 0x8ca6ff, metalness: 0.8, roughness: 0.2 })
    );
    const light = new THREE.PointLight(0xc0fb50, 5, 18);
    light.position.set(3, 3, 4);
    const light2 = new THREE.PointLight(0x8ca6ff, 5, 18);
    light2.position.set(-4, -2, 3);
    scene.add(light, light2);
    rig.add(core, inner);
    rig.position.x = 1.6;
    scene.add(rig);

    gsap.registerPlugin(ScrollTrigger);
    const hud = document.getElementById('act-hud');
    document.querySelectorAll('.act').forEach((sec) => {
      const card = sec.querySelector('.act-card');
      gsap.from(card, {
        y: 55, opacity: 0, duration: 0.9, ease: 'power3.out',
        scrollTrigger: {
          trigger: sec, start: 'top 70%',
          onEnter: () => (hud.textContent = sec.dataset.act),
          onEnterBack: () => (hud.textContent = sec.dataset.act),
        }
      });
    });

    gsap.timeline({ scrollTrigger: { trigger: 'main', start: 'top top', end: 'bottom bottom', scrub: 1.2 } })
      .to(rig.position, { x: -1.4, y: 0.4, z: 1.4, duration: 1 })
      .to(rig.rotation, { y: Math.PI * 2.5, x: 0.6, duration: 2 }, 0)
      .to(rig.position, { x: 1.2, y: -0.3, z: 0.4, duration: 1 });

    const clock = new THREE.Clock();
    function tick() {
      requestAnimationFrame(tick);
      const t = clock.getElapsedTime();
      core.rotation.y = t * 0.25;
      inner.rotation.x = -t * 0.35;
      renderer.render(scene, camera);
    }
    tick();

    window.addEventListener('resize', () => {
      camera.aspect = window.innerWidth / window.innerHeight;
      camera.updateProjectionMatrix();
      renderer.setSize(window.innerWidth, window.innerHeight);
    });
  </script>
</body>
</html>"""

    examples.append({
        "id": "aww_kpr_story_verse",
        "category": "awwwards_story_world",
        "palette": "kpr_cyber_acid",
        "prompt": "Build a multi-act cyber-editorial interactive story website inspired by kprverse.com with void black (#050507), cyber acid green (#C0FB50), holographic periwinkle (#8CA6FF), chamfered HUD cards, Three.js wireframe relic, and GSAP ScrollTrigger act tracking.",
        "response": (
            "### Art Direction — Kronos Verse (KPR-Style Story World)\n"
            "- **Palette (Void & Cyber Acid):** `--bg: #050507`, `--acid: #C0FB50`, `--holo: #8CA6FF`, `--ink: #FFFFFF`\n"
            "- **Typography:** `Syne` bold geometric display + `IBM Plex Mono` live transmission HUD.\n"
            "- **3D Scene:** Dual-mesh Three.js wireframe icosahedron + metallic dodecahedron core choreographed across acts.\n"
            "- **GSAP + Lenis:** Chamfered `clip-path` story cards + live `ScrollTrigger` HUD act updates.\n\n"
            f"```html\n{kpr_html}\n```"
        ),
    })

    # 5. BEACHHACK INSPIRED — Electric Ocean Cobalt & Sunset Flamingo GLSL Wave Shader
    beach_html = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>TIDAL HACK 08 — Coastal Night 3D Wave Hackathon</title>
  <link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@500&family=Syne:wght@700;800&family=Plus+Jakarta+Sans:wght@400;600&display=swap" rel="stylesheet" />
  <style>
    :root {
      --bg: #07090F;
      --surface: #0F1526;
      --cobalt: #1A4FF1;
      --pink: #FD88D2;
      --ink: #FFFFFF;
      --muted: #98A6C7;
      --border: rgba(253, 136, 210, 0.22);
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body { background: var(--bg); color: var(--ink); font-family: 'Plus Jakarta Sans', sans-serif; overflow-x: hidden; }
    #wave-canvas { position: fixed; inset: 0; width: 100vw; height: 100vh; z-index: 0; pointer-events: none; }
    main { position: relative; z-index: 10; }
    .hero {
      min-height: 100vh; display: grid; place-items: center; text-align: center;
      padding: 4rem 1.5rem;
    }
    .kicker {
      display: inline-block; padding: 0.45rem 1rem; border-radius: 999px;
      border: 1px solid var(--border); background: rgba(26, 79, 241, 0.22);
      font-family: 'JetBrains Mono', monospace; font-size: 0.76rem; letter-spacing: 0.14em; color: var(--pink);
      margin-bottom: 1.5rem;
    }
    h1 {
      font-family: 'Syne', sans-serif; font-size: clamp(3.2rem, 9vw, 8.2rem);
      line-height: 0.9; letter-spacing: -0.04em; margin-bottom: 1.4rem;
    }
    h1 span { color: var(--pink); }
    .sub { max-width: 52ch; margin: 0 auto 2.2rem; color: var(--muted); font-size: 1.1rem; line-height: 1.65; }
    .cta {
      padding: 1rem 2.2rem; border-radius: 999px; border: none;
      background: linear-gradient(135deg, var(--cobalt), var(--pink));
      color: #fff; font-family: 'JetBrains Mono', monospace; font-weight: 600;
      letter-spacing: 0.1em; text-transform: uppercase; cursor: pointer;
    }
    .tracks {
      padding: 5rem clamp(1.5rem, 6vw, 5rem); max-width: 1200px; margin: 0 auto;
      display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 1.4rem;
    }
    .track-card {
      padding: 2rem; border-radius: 20px; background: rgba(15, 21, 38, 0.78);
      border: 1px solid var(--border); backdrop-filter: blur(14px);
    }
    .track-card h3 { font-family: 'Syne', sans-serif; font-size: 1.5rem; margin-bottom: 0.65rem; color: var(--pink); }
    .track-card p { color: var(--muted); line-height: 1.65; }
  </style>
  <script type="importmap">
    { "imports": { "three": "https://unpkg.com/three@0.170.0/build/three.module.js" } }
  </script>
</head>
<body>
  <canvas id="wave-canvas"></canvas>
  <main>
    <section class="hero">
      <div>
        <div class="kicker">36 HOURS BY THE SHORE · SEASON 08</div>
        <h1>SHIP BY THE<br /><span>ELECTRIC TIDE.</span></h1>
        <p class="sub">Coastal midnight cobalt meets neon flamingo surf in a live Three.js ocean-wave mesh hackathon experience.</p>
        <button class="cta">Apply for Season 08</button>
      </div>
    </section>
    <section class="tracks">
      <article class="track-card"><h3>01 / Ocean AI</h3><p>Autonomous coastal robotics, marine conservation models, and edge-inference sensors.</p></article>
      <article class="track-card"><h3>02 / Creative WebGL</h3><p>Interactive 3D storytelling tools, audio-reactive shaders, and real-time collaborative canvases.</p></article>
      <article class="track-card"><h3>03 / Open Hardware</h3><p>Solar-powered mesh beacons, wearable telemetry, and resilient off-grid maker builds.</p></article>
    </section>
  </main>
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.12.7/dist/gsap.min.js"></script>
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.12.7/dist/ScrollTrigger.min.js"></script>
  <script type="module">
    import * as THREE from 'three';

    const canvas = document.getElementById('wave-canvas');
    const renderer = new THREE.WebGLRenderer({ canvas, antialias: true });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.setSize(window.innerWidth, window.innerHeight);

    const scene = new THREE.Scene();
    scene.background = new THREE.Color(0x07090f);
    scene.fog = new THREE.FogExp2(0x07090f, 0.08);
    const camera = new THREE.PerspectiveCamera(50, window.innerWidth / window.innerHeight, 0.1, 100);
    camera.position.set(0, 3.2, 8.5);
    camera.lookAt(0, 0, 0);

    const geo = new THREE.PlaneGeometry(24, 24, 90, 90);
    geo.rotateX(-Math.PI / 2);
    const mat = new THREE.ShaderMaterial({
      wireframe: true,
      uniforms: { uTime: { value: 0 }, uColA: { value: new THREE.Color('#1A4FF1') }, uColB: { value: new THREE.Color('#FD88D2') } },
      vertexShader: `
        uniform float uTime; varying float vH;
        void main() {
          vec3 p = position;
          float h = sin(p.x * 0.55 + uTime * 1.1) * 0.55 + cos(p.z * 0.45 + uTime * 0.9) * 0.55;
          p.y += h; vH = h;
          gl_Position = projectionMatrix * modelViewMatrix * vec4(p, 1.0);
        }`,
      fragmentShader: `
        uniform vec3 uColA; uniform vec3 uColB; varying float vH;
        void main() { gl_FragColor = vec4(mix(uColA, uColB, smoothstep(-0.9, 0.9, vH)), 0.72); }`
    });
    scene.add(new THREE.Mesh(geo, mat));

    gsap.registerPlugin(ScrollTrigger);
    gsap.from('.hero > div > *', { y: 40, opacity: 0, stagger: 0.11, duration: 0.95, ease: 'power4.out' });
    gsap.from('.track-card', { y: 50, opacity: 0, stagger: 0.14, duration: 0.85, scrollTrigger: { trigger: '.tracks', start: 'top 80%' } });

    const clock = new THREE.Clock();
    function loop() {
      requestAnimationFrame(loop);
      mat.uniforms.uTime.value = clock.getElapsedTime();
      renderer.render(scene, camera);
    }
    loop();
    window.addEventListener('resize', () => {
      camera.aspect = window.innerWidth / window.innerHeight;
      camera.updateProjectionMatrix();
      renderer.setSize(window.innerWidth, window.innerHeight);
    });
  </script>
</body>
</html>"""

    examples.append({
        "id": "aww_beachhack_coastal",
        "category": "awwwards_event_3d",
        "palette": "beachhack_cobalt_pink",
        "prompt": "Design a beachside tech hackathon website inspired by beachhack.in using deep coastal midnight (#07090F), electric ocean cobalt (#1A4FF1), and sunset flamingo pink (#FD88D2) with a Three.js GLSL wireframe ocean wave shader and GSAP scroll animations.",
        "response": (
            "### Art Direction — Tidal Hack 08 (BeachHack-Inspired)\n"
            "- **Palette (Electric Tide & Sunset Flamingo):** `--bg: #07090F`, `--cobalt: #1A4FF1`, `--pink: #FD88D2`, `--ink: #FFFFFF`\n"
            "- **3D Shader Stage:** Real-time Three.js GLSL vertex-displaced wireframe ocean wave field shifting between cobalt troughs and flamingo crests.\n"
            "- **GSAP Motion:** Staggered hero entrance + ScrollTrigger coastal track cards.\n\n"
            f"```html\n{beach_html}\n```"
        ),
    })

    # 6. YUGAANTAR INSPIRED — Celestial Navy & Starlight Ice 3D Astrolabe Tech Fest
    yug_html = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>ASTRALIS 2026 — Celestial 3D Astrolabe Tech Festival</title>
  <link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,600;1,500&family=IBM+Plex+Mono:wght@400;500&family=Space+Grotesk:wght@400;600&display=swap" rel="stylesheet" />
  <style>
    :root {
      --bg: #07122B;
      --surface: #0D1E45;
      --ice: #8BBCE6;
      --gold: #E6C16C;
      --ink: #F2F6FC;
      --muted: #8FA7C9;
      --border: rgba(139, 188, 230, 0.22);
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body { background: var(--bg); color: var(--ink); font-family: 'Space Grotesk', sans-serif; overflow-x: hidden; }
    #astro-canvas { position: fixed; inset: 0; width: 100vw; height: 100vh; z-index: 0; pointer-events: none; }
    main { position: relative; z-index: 10; }
    .hero {
      min-height: 100vh; display: flex; flex-direction: column; justify-content: center;
      padding: 4rem clamp(1.5rem, 7vw, 6rem); max-width: 900px;
    }
    .tag { font-family: 'IBM Plex Mono', monospace; font-size: 0.78rem; letter-spacing: 0.2em; color: var(--gold); margin-bottom: 1.2rem; }
    h1 { font-family: 'Cormorant Garamond', serif; font-size: clamp(3.6rem, 9vw, 8.2rem); line-height: 0.92; margin-bottom: 1.3rem; }
    h1 em { color: var(--ice); font-style: italic; }
    .lead { color: var(--muted); max-width: 50ch; font-size: 1.08rem; line-height: 1.7; }
    .schedule {
      padding: 5rem clamp(1.5rem, 7vw, 6rem); max-width: 1120px; margin: 0 auto;
      display: grid; gap: 1rem;
    }
    .row {
      display: grid; grid-template-columns: 120px 1fr auto; gap: 1.5rem; align-items: center;
      padding: 1.5rem 2rem; border: 1px solid var(--border); border-radius: 16px;
      background: rgba(13, 30, 69, 0.72); backdrop-filter: blur(14px);
    }
    .time { font-family: 'IBM Plex Mono', monospace; color: var(--gold); font-size: 0.85rem; }
    .row h3 { font-family: 'Cormorant Garamond', serif; font-size: 1.75rem; }
    .pill { font-family: 'IBM Plex Mono', monospace; font-size: 0.72rem; color: var(--ice); border: 1px solid var(--border); padding: 0.35rem 0.8rem; border-radius: 999px; }
  </style>
  <script type="importmap">
    { "imports": { "three": "https://unpkg.com/three@0.170.0/build/three.module.js" } }
  </script>
</head>
<body>
  <canvas id="astro-canvas"></canvas>
  <main>
    <section class="hero">
      <div class="tag">EPOCH 2026 · CELESTIAL TECH & DESIGN FESTIVAL</div>
      <h1>WHERE EPOCHS<br /><em>CONVERGE.</em></h1>
      <p class="lead">Deep celestial navy, starlight ice blue, and astrolabe gold frame a 3D orbital flagship for builders, researchers, and creative technologists.</p>
    </section>
    <section class="schedule">
      <div class="row"><span class="time">DAY 01 · 10:00</span><h3>Keynote: Autonomous Intelligence & Craft</h3><span class="pill">MAIN STAGE</span></div>
      <div class="row"><span class="time">DAY 01 · 15:00</span><h3>3D WebGL & Shader Arena</h3><span class="pill">DESIGN LAB</span></div>
      <div class="row"><span class="time">DAY 02 · 19:30</span><h3>Celestial Synth & Projection Finale</h3><span class="pill">AMPHITHEATER</span></div>
    </section>
  </main>
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.12.7/dist/gsap.min.js"></script>
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.12.7/dist/ScrollTrigger.min.js"></script>
  <script type="module">
    import * as THREE from 'three';

    const canvas = document.getElementById('astro-canvas');
    const renderer = new THREE.WebGLRenderer({ canvas, antialias: true });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.setSize(window.innerWidth, window.innerHeight);

    const scene = new THREE.Scene();
    scene.background = new THREE.Color(0x07122b);
    const camera = new THREE.PerspectiveCamera(44, window.innerWidth / window.innerHeight, 0.1, 100);
    camera.position.set(0, 0, 7.2);

    scene.add(new THREE.AmbientLight(0x8bbce6, 0.6));
    const goldLight = new THREE.PointLight(0xe6c16c, 5.5, 22);
    goldLight.position.set(4, 4, 5);
    scene.add(goldLight);

    const astrolabe = new THREE.Group();
    const goldMat = new THREE.MeshStandardMaterial({ color: 0xe6c16c, metalness: 0.9, roughness: 0.2 });
    const iceMat = new THREE.MeshStandardMaterial({ color: 0x8bbce6, metalness: 0.7, roughness: 0.25 });
    const r1 = new THREE.Mesh(new THREE.TorusGeometry(2.3, 0.03, 20, 120), goldMat);
    const r2 = new THREE.Mesh(new THREE.TorusGeometry(1.75, 0.025, 20, 100), iceMat);
    const r3 = new THREE.Mesh(new THREE.TorusGeometry(1.2, 0.02, 20, 90), goldMat);
    const star = new THREE.Mesh(new THREE.OctahedronGeometry(0.42, 0), goldMat);
    astrolabe.add(r1, r2, r3, star);
    astrolabe.position.x = 1.8;
    scene.add(astrolabe);

    gsap.registerPlugin(ScrollTrigger);
    gsap.from('.hero > *', { y: 40, opacity: 0, stagger: 0.12, duration: 1.0, ease: 'power4.out' });
    gsap.from('.row', { x: -40, opacity: 0, stagger: 0.14, duration: 0.85, scrollTrigger: { trigger: '.schedule', start: 'top 80%' } });
    gsap.to(astrolabe.rotation, { y: Math.PI * 2, scrollTrigger: { trigger: 'main', start: 'top top', end: 'bottom bottom', scrub: 1.3 } });

    const clock = new THREE.Clock();
    function tick() {
      requestAnimationFrame(tick);
      const t = clock.getElapsedTime();
      r1.rotation.x = t * 0.22;
      r2.rotation.y = t * 0.34;
      r3.rotation.z = -t * 0.28;
      star.rotation.y = t * 0.6;
      renderer.render(scene, camera);
    }
    tick();
    window.addEventListener('resize', () => {
      camera.aspect = window.innerWidth / window.innerHeight;
      camera.updateProjectionMatrix();
      renderer.setSize(window.innerWidth, window.innerHeight);
    });
  </script>
</body>
</html>"""

    examples.append({
        "id": "aww_yugaantar_celestial",
        "category": "awwwards_event_3d",
        "palette": "yugaantar_celestial",
        "prompt": "Build a futuristic-mythic tech festival website inspired by yugaantar.org using deep celestial indigo (#07122B), starlight ice blue (#8BBCE6), and astrolabe gold (#E6C16C), featuring a Three.js rotating 3D astrolabe and GSAP ScrollTrigger animations.",
        "response": (
            "### Art Direction — Astralis 2026 (Yugaantar-Inspired)\n"
            "- **Palette (Celestial Navy & Astrolabe Gold):** `--bg: #07122B`, `--surface: #0D1E45`, `--ice: #8BBCE6`, `--gold: #E6C16C`\n"
            "- **Typography:** `Cormorant Garamond` mythic serif + `IBM Plex Mono` schedule metadata.\n"
            "- **3D Centerpiece:** Multi-ring Three.js celestial astrolabe with metallic gold & ice rings.\n\n"
            f"```html\n{yug_html}\n```"
        ),
    })

    return examples
