"""Custom GLSL Shader Hero Templates + GSAP Pinned Horizontal Scroll & Kinetic Editorial Storytelling.
Provides real-time procedural visual art (liquid metal, silk waves, aurora plasma, topographic terrain)
plus rich generative SVG art so the model produces complete visual designs without broken external images.
"""

from palettes import PALETTES


def build_glsl_shader_hero(spec: dict) -> dict:
    """Interactive Three.js GLSL ShaderMaterial hero + GSAP animated editorial sections."""
    p = PALETTES[spec["palette"]]
    shader_type = spec["shader_type"]

    if shader_type == "liquid_silk":
        frag_shader = """
      uniform float uTime;
      uniform vec2 uMouse;
      uniform vec2 uRes;
      uniform vec3 uColA;
      uniform vec3 uColB;
      uniform vec3 uColC;
      varying vec2 vUv;

      float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
      float noise(vec2 p) {
        vec2 i = floor(p), f = fract(p);
        f = f * f * (3.0 - 2.0 * f);
        return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x),
                   mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x), f.y);
      }
      float fbm(vec2 p) {
        float v = 0.0, a = 0.5;
        for (int i = 0; i < 5; i++) {
          v += a * noise(p);
          p = mat2(0.8, 0.6, -0.6, 0.8) * p * 2.02;
          a *= 0.5;
        }
        return v;
      }

      void main() {
        vec2 uv = (gl_FragCoord.xy - 0.5 * uRes) / min(uRes.x, uRes.y);
        vec2 m = (uMouse - 0.5) * 0.6;
        float t = uTime * 0.22;
        vec2 q = vec2(fbm(uv * 2.1 + t + m), fbm(uv * 2.1 - t * 0.8 + vec2(5.2, 1.3)));
        vec2 r = vec2(fbm(uv * 2.5 + 3.2 * q + vec2(1.7, 9.2) + 0.15 * t),
                      fbm(uv * 2.5 + 3.2 * q + vec2(8.3, 2.8) - 0.12 * t));
        float f = fbm(uv * 1.8 + 2.4 * r);
        vec3 col = mix(uColA, uColB, smoothstep(0.18, 0.72, f));
        col = mix(col, uColC, smoothstep(0.55, 0.96, length(r) * 0.72));
        float sheen = pow(max(0.0, dot(normalize(vec3(r, 0.6)), normalize(vec3(m, 1.0)))), 6.0);
        col += uColC * sheen * 0.35;
        gl_FragColor = vec4(col, 1.0);
      }
"""
    else:
        frag_shader = """
      uniform float uTime;
      uniform vec2 uMouse;
      uniform vec2 uRes;
      uniform vec3 uColA;
      uniform vec3 uColB;
      uniform vec3 uColC;
      varying vec2 vUv;

      void main() {
        vec2 uv = (gl_FragCoord.xy - 0.5 * uRes) / min(uRes.x, uRes.y);
        vec2 m = (uMouse - 0.5) * 0.45;
        float t = uTime * 0.35;
        float wave = 0.0;
        for (float i = 1.0; i <= 5.0; i++) {
          uv.x += (0.28 / i) * sin(i * 3.1 * uv.y + t + m.x * 2.5);
          uv.y += (0.28 / i) * cos(i * 2.7 * uv.x - t * 0.8 + m.y * 2.5);
          wave += sin(uv.x * 3.0 + uv.y * 2.5);
        }
        float bands = 0.5 + 0.5 * sin(wave * 1.4 + t);
        float contour = smoothstep(0.86, 0.98, abs(sin(wave * 4.5)));
        vec3 col = mix(uColA, uColB, smoothstep(0.15, 0.85, bands));
        col = mix(col, uColC, contour * 0.75);
        gl_FragColor = vec4(col, 1.0);
      }
"""

    cards_html = "\n".join(
        f"""        <article class="bento-card">
          <span class="card-num">0{i + 1}</span>
          <h3>{c['title']}</h3>
          <p>{c['desc']}</p>
          <span class="card-tag">{c['tag']}</span>
        </article>"""
        for i, c in enumerate(spec["cards"])
    )

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{spec['brand']} — Procedural GLSL & GSAP Experience</title>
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
      --font-serif: '{p['serif_font']}', serif;
      --font-body: '{p['body_font']}', sans-serif;
      --font-mono: '{p['mono_font']}', monospace;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      background: var(--bg);
      color: var(--ink);
      font-family: var(--font-body);
      overflow-x: hidden;
    }}
    .hero-wrap {{
      position: relative;
      min-height: 100vh;
      display: grid;
      grid-template-rows: auto 1fr auto;
      padding: 1.5rem clamp(1.5rem, 5vw, 4rem) 2.5rem;
      overflow: hidden;
    }}
    #shader-canvas {{
      position: absolute;
      inset: 0;
      width: 100%;
      height: 100%;
      z-index: 0;
    }}
    .hero-scrim {{
      position: absolute;
      inset: 0;
      z-index: 1;
      background: radial-gradient(circle at 25% 55%, color-mix(in srgb, var(--bg) 52%, transparent), color-mix(in srgb, var(--bg) 82%, transparent));
    }}
    .topbar, .hero-center, .hero-foot {{ position: relative; z-index: 2; }}
    .topbar {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      padding-bottom: 1.2rem;
      border-bottom: 1px solid var(--border);
    }}
    .logo {{
      font-family: var(--font-display);
      font-weight: 700;
      letter-spacing: 0.14em;
      text-transform: uppercase;
    }}
    .badge {{
      font-family: var(--font-mono);
      font-size: 0.74rem;
      padding: 0.45rem 0.9rem;
      border-radius: 999px;
      border: 1px solid var(--border);
      background: color-mix(in srgb, var(--surface) 65%, transparent);
      backdrop-filter: blur(10px);
    }}
    .hero-center {{
      align-self: center;
      max-width: 960px;
      padding: 4rem 0;
    }}
    .reveal-mask {{ overflow: hidden; display: block; }}
    .hero-title {{
      font-family: var(--font-display);
      font-size: clamp(3rem, 8vw, 7rem);
      line-height: 0.95;
      letter-spacing: -0.03em;
    }}
    .hero-title em {{
      font-family: var(--font-serif);
      font-style: italic;
      font-weight: 400;
      color: var(--accent);
    }}
    .hero-copy {{
      margin-top: 1.6rem;
      max-width: 54ch;
      font-size: 1.12rem;
      line-height: 1.65;
      color: var(--muted);
    }}
    .hero-actions {{
      margin-top: 2.2rem;
      display: flex;
      flex-wrap: wrap;
      gap: 1rem;
    }}
    .btn-primary {{
      padding: 0.95rem 1.8rem;
      border-radius: 999px;
      border: none;
      background: var(--accent);
      color: var(--bg);
      font-family: var(--font-mono);
      font-size: 0.8rem;
      letter-spacing: 0.1em;
      text-transform: uppercase;
      font-weight: 600;
      cursor: pointer;
    }}
    .btn-ghost {{
      padding: 0.95rem 1.8rem;
      border-radius: 999px;
      border: 1px solid var(--border);
      background: color-mix(in srgb, var(--surface) 50%, transparent);
      color: var(--ink);
      font-family: var(--font-mono);
      font-size: 0.8rem;
      letter-spacing: 0.1em;
      text-transform: uppercase;
      cursor: pointer;
      backdrop-filter: blur(10px);
    }}
    .hero-foot {{
      display: flex;
      justify-content: space-between;
      font-family: var(--font-mono);
      font-size: 0.74rem;
      color: var(--muted);
      letter-spacing: 0.12em;
      text-transform: uppercase;
    }}
    .bento-section {{
      padding: 6rem clamp(1.5rem, 5vw, 4rem);
      max-width: 1320px;
      margin: 0 auto;
    }}
    .section-head {{
      display: flex;
      justify-content: space-between;
      align-items: flex-end;
      gap: 2rem;
      margin-bottom: 3rem;
      flex-wrap: wrap;
    }}
    .section-head h2 {{
      font-family: var(--font-display);
      font-size: clamp(2rem, 4.4vw, 3.6rem);
      line-height: 1.04;
    }}
    .bento-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
      gap: 1.4rem;
    }}
    .bento-card {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 20px;
      padding: 2rem;
      display: flex;
      flex-direction: column;
      gap: 1rem;
      transition: transform 0.35s cubic-bezier(0.22, 1, 0.36, 1), border-color 0.3s ease;
    }}
    .bento-card:hover {{
      transform: translateY(-6px);
      border-color: var(--accent);
    }}
    .card-num {{
      font-family: var(--font-mono);
      font-size: 0.78rem;
      color: var(--accent);
    }}
    .bento-card h3 {{
      font-family: var(--font-display);
      font-size: 1.5rem;
      line-height: 1.15;
    }}
    .bento-card p {{
      color: var(--muted);
      line-height: 1.65;
      flex: 1;
    }}
    .card-tag {{
      align-self: flex-start;
      font-family: var(--font-mono);
      font-size: 0.7rem;
      text-transform: uppercase;
      letter-spacing: 0.1em;
      padding: 0.35rem 0.75rem;
      border-radius: 999px;
      background: color-mix(in srgb, var(--accent) 16%, transparent);
      color: var(--accent-2);
    }}
  </style>
  <script type="importmap">
    {{ "imports": {{ "three": "https://unpkg.com/three@0.170.0/build/three.module.js" }} }}
  </script>
</head>
<body>
  <section class="hero-wrap">
    <canvas id="shader-canvas"></canvas>
    <div class="hero-scrim"></div>
    <header class="topbar">
      <div class="logo">{spec['brand']}</div>
      <div class="badge">{spec['badge']}</div>
    </header>
    <div class="hero-center">
      <h1 class="hero-title">
        <span class="reveal-mask"><span class="line">{spec['line1']}</span></span>
        <span class="reveal-mask"><span class="line"><em>{spec['line2']}</em></span></span>
      </h1>
      <p class="hero-copy">{spec['copy']}</p>
      <div class="hero-actions">
        <button class="btn-primary magnetic">{spec['primary_cta']}</button>
        <button class="btn-ghost magnetic">{spec['secondary_cta']}</button>
      </div>
    </div>
    <div class="hero-foot">
      <span>GLSL PROCEDURAL CANVAS</span>
      <span>60 FPS · THREE.JS + GSAP</span>
    </div>
  </section>

  <section class="bento-section">
    <div class="section-head">
      <h2>{spec['section_title']}</h2>
      <span class="badge">{p['name']}</span>
    </div>
    <div class="bento-grid">
{cards_html}
    </div>
  </section>

  <script src="https://cdn.jsdelivr.net/npm/gsap@3.12.7/dist/gsap.min.js"></script>
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.12.7/dist/ScrollTrigger.min.js"></script>
  <script type="module">
    import * as THREE from 'three';

    const canvas = document.getElementById('shader-canvas');
    const renderer = new THREE.WebGLRenderer({{ canvas, antialias: true }});
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.setSize(window.innerWidth, window.innerHeight);

    const scene = new THREE.Scene();
    const camera = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);

    const uniforms = {{
      uTime: {{ value: 0 }},
      uMouse: {{ value: new THREE.Vector2(0.5, 0.5) }},
      uRes: {{ value: new THREE.Vector2(window.innerWidth, window.innerHeight) }},
      uColA: {{ value: new THREE.Color('{p['bg']}') }},
      uColB: {{ value: new THREE.Color('{p['accent_2']}') }},
      uColC: {{ value: new THREE.Color('{p['accent']}') }},
    }};

    const mat = new THREE.ShaderMaterial({{
      uniforms,
      vertexShader: `varying vec2 vUv; void main() {{ vUv = uv; gl_Position = vec4(position, 1.0); }}`,
      fragmentShader: `{frag_shader}`,
    }});

    scene.add(new THREE.Mesh(new THREE.PlaneGeometry(2, 2), mat));

    const targetMouse = new THREE.Vector2(0.5, 0.5);
    window.addEventListener('pointermove', (e) => {{
      targetMouse.set(e.clientX / window.innerWidth, 1.0 - e.clientY / window.innerHeight);
    }});

    // GSAP kinetic reveal + magnetic buttons + ScrollTrigger stagger
    gsap.registerPlugin(ScrollTrigger);
    gsap.from('.hero-title .line', {{
      yPercent: 115, duration: 1.15, stagger: 0.14, ease: 'power4.out'
    }});
    gsap.from('.hero-copy, .hero-actions', {{
      y: 28, opacity: 0, duration: 0.9, delay: 0.35, stagger: 0.12, ease: 'power3.out'
    }});
    gsap.from('.bento-card', {{
      y: 50, opacity: 0, duration: 0.85, stagger: 0.12, ease: 'power3.out',
      scrollTrigger: {{ trigger: '.bento-grid', start: 'top 80%' }}
    }});

    document.querySelectorAll('.magnetic').forEach((btn) => {{
      btn.addEventListener('pointermove', (e) => {{
        const r = btn.getBoundingClientRect();
        const dx = (e.clientX - r.left - r.width / 2) * 0.24;
        const dy = (e.clientY - r.top - r.height / 2) * 0.24;
        gsap.to(btn, {{ x: dx, y: dy, duration: 0.35, ease: 'power2.out' }});
      }});
      btn.addEventListener('pointerleave', () => {{
        gsap.to(btn, {{ x: 0, y: 0, duration: 0.55, ease: 'elastic.out(1, 0.45)' }});
      }});
    }});

    const clock = new THREE.Clock();
    function loop() {{
      requestAnimationFrame(loop);
      uniforms.uTime.value = clock.getElapsedTime();
      uniforms.uMouse.value.lerp(targetMouse, 0.06);
      renderer.render(scene, camera);
    }}
    loop();

    window.addEventListener('resize', () => {{
      renderer.setSize(window.innerWidth, window.innerHeight);
      uniforms.uRes.value.set(window.innerWidth, window.innerHeight);
    }});
  </script>
</body>
</html>"""

    header = (
        f"### Art Direction — {spec['brand']}\n"
        f"- **Palette ({p['name']}):** `--bg: {p['bg']}`, `--surface: {p['surface']}`, `--ink: {p['ink']}`, `--accent: {p['accent']}`, `--accent-2: {p['accent_2']}`\n"
        f"- **Typography:** `{p['display_font']}` + `{p['serif_font']}` + `{p['mono_font']}`\n"
        f"- **Procedural Visual Engine:** Custom Three.js GLSL `{shader_type}` fragment shader reacting to cursor velocity in real time.\n"
        f"- **GSAP Choreography:** Split-line mask reveal (`power4.out`), elastic magnetic CTAs, and ScrollTrigger bento card stagger.\n\n"
    )
    return {
        "id": spec["id"],
        "category": "glsl_shader_hero",
        "palette": spec["palette"],
        "prompt": spec["prompt"],
        "response": header + f"```html\n{html}\n```",
    }


def build_pinned_horizontal_editorial(spec: dict) -> dict:
    """GSAP ScrollTrigger pinned horizontal storytelling exhibition with bespoke generative SVG art."""
    p = PALETTES[spec["palette"]]

    panels_html = "\n".join(
        f"""        <article class="panel">
          <div class="panel-visual">
            <svg viewBox="0 0 420 520" class="art-svg" aria-hidden="true">
              <defs>
                <radialGradient id="g{i}" cx="{35 + i * 15}%" cy="{30 + i * 12}%" r="70%">
                  <stop offset="0%" stop-color="{p['accent']}" stop-opacity="0.92" />
                  <stop offset="55%" stop-color="{p['accent_2']}" stop-opacity="0.55" />
                  <stop offset="100%" stop-color="{p['surface']}" stop-opacity="0.1" />
                </radialGradient>
              </defs>
              <rect width="420" height="520" rx="22" fill="{p['surface_alt']}" />
              <circle cx="{170 + i * 28}" cy="{210 - i * 15}" r="{120 + i * 12}" fill="url(#g{i})" />
              <path d="M 30 {390 - i * 20} Q 210 {160 + i * 35} 390 {360 - i * 15}" stroke="{p['ink']}" stroke-width="1.5" fill="none" opacity="0.55" />
              <circle cx="{260 - i * 25}" cy="{320 - i * 20}" r="54" stroke="{p['accent']}" stroke-width="1.5" fill="none" />
              <text x="28" y="486" fill="{p['muted']}" font-family="monospace" font-size="11" letter-spacing="3">PLATE 0{i + 1} // {panel['plate']}</text>
            </svg>
          </div>
          <div class="panel-copy">
            <span class="panel-idx">CHAPTER 0{i + 1}</span>
            <h2>{panel['title']}</h2>
            <p>{panel['body']}</p>
            <div class="panel-meta">{panel['meta']}</div>
          </div>
        </article>"""
        for i, panel in enumerate(spec["panels"])
    )

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{spec['brand']} — Horizontal Editorial Exhibition</title>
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
      overflow-x: hidden;
    }}
    .intro {{
      min-height: 100vh;
      padding: 3rem clamp(1.5rem, 6vw, 5rem);
      display: grid;
      align-content: space-between;
      border-bottom: 1px solid var(--border);
    }}
    .intro-top {{
      display: flex;
      justify-content: space-between;
      font-family: var(--font-mono);
      font-size: 0.78rem;
      letter-spacing: 0.14em;
      text-transform: uppercase;
      color: var(--muted);
    }}
    .intro h1 {{
      font-family: var(--font-display);
      font-size: clamp(3.4rem, 9.5vw, 8.6rem);
      line-height: 0.9;
      letter-spacing: -0.035em;
      max-width: 12ch;
    }}
    .intro h1 em {{
      font-family: var(--font-serif);
      font-style: italic;
      color: var(--accent);
      font-weight: 400;
    }}
    .intro-sub {{
      max-width: 48ch;
      font-size: 1.1rem;
      line-height: 1.65;
      color: var(--muted);
    }}
    .horizontal-shell {{
      overflow: hidden;
      background: var(--bg);
    }}
    .horizontal-track {{
      display: flex;
      width: max-content;
      padding: 4rem clamp(1.5rem, 5vw, 4rem);
      gap: clamp(2rem, 5vw, 4.5rem);
      align-items: center;
      min-height: 100vh;
    }}
    .panel {{
      width: min(82vw, 920px);
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: clamp(1.5rem, 4vw, 3.5rem);
      align-items: center;
      padding: clamp(1.5rem, 3vw, 2.6rem);
      border-radius: 26px;
      border: 1px solid var(--border);
      background: var(--surface);
    }}
    @media (max-width: 780px) {{
      .panel {{ grid-template-columns: 1fr; width: 88vw; }}
    }}
    .art-svg {{ width: 100%; height: auto; display: block; border-radius: 18px; }}
    .panel-idx {{
      font-family: var(--font-mono);
      font-size: 0.74rem;
      letter-spacing: 0.16em;
      color: var(--accent);
      display: block;
      margin-bottom: 1rem;
    }}
    .panel-copy h2 {{
      font-family: var(--font-display);
      font-size: clamp(1.9rem, 3.6vw, 3rem);
      line-height: 1.05;
      margin-bottom: 1.1rem;
    }}
    .panel-copy p {{
      color: var(--muted);
      line-height: 1.72;
      margin-bottom: 1.8rem;
    }}
    .panel-meta {{
      font-family: var(--font-mono);
      font-size: 0.74rem;
      letter-spacing: 0.1em;
      text-transform: uppercase;
      padding-top: 1rem;
      border-top: 1px solid var(--border);
      color: var(--accent-2);
    }}
    .outro {{
      min-height: 60vh;
      display: grid;
      place-items: center;
      text-align: center;
      padding: 4rem 1.5rem;
      border-top: 1px solid var(--border);
    }}
    .outro h2 {{
      font-family: var(--font-display);
      font-size: clamp(2.2rem, 5vw, 4.4rem);
      margin-bottom: 1rem;
    }}
  </style>
</head>
<body>
  <section class="intro">
    <div class="intro-top">
      <span>{spec['brand']}</span>
      <span>CURATED EXHIBITION · GSAP PINNED GALLERY</span>
    </div>
    <div>
      <h1>{spec['headline']} <em>{spec['headline_em']}</em></h1>
    </div>
    <p class="intro-sub">{spec['intro_sub']}</p>
  </section>

  <section class="horizontal-shell">
    <div class="horizontal-track">
{panels_html}
    </div>
  </section>

  <section class="outro">
    <div>
      <h2>{spec['outro']}</h2>
      <p class="intro-sub">{spec['outro_sub']}</p>
    </div>
  </section>

  <script src="https://cdn.jsdelivr.net/npm/gsap@3.12.7/dist/gsap.min.js"></script>
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.12.7/dist/ScrollTrigger.min.js"></script>
  <script>
    gsap.registerPlugin(ScrollTrigger);

    gsap.from('.intro h1, .intro-sub', {{
      y: 50, opacity: 0, duration: 1.05, stagger: 0.16, ease: 'power4.out'
    }});

    const track = document.querySelector('.horizontal-track');
    const getScrollAmount = () => -(track.scrollWidth - window.innerWidth + 80);

    const horizontalTween = gsap.to(track, {{
      x: getScrollAmount,
      ease: 'none',
      scrollTrigger: {{
        trigger: '.horizontal-shell',
        start: 'top top',
        end: () => `+=${{Math.abs(getScrollAmount())}}`,
        pin: true,
        scrub: 1.1,
        invalidateOnRefresh: true
      }}
    }});

    document.querySelectorAll('.panel .art-svg').forEach((svg) => {{
      gsap.from(svg, {{
        scale: 0.9, opacity: 0.4, duration: 0.8, ease: 'power2.out',
        scrollTrigger: {{
          trigger: svg,
          containerAnimation: horizontalTween,
          start: 'left 85%',
          toggleActions: 'play none none reverse'
        }}
      }});
    }});
  </script>
</body>
</html>"""

    header = (
        f"### Art Direction — {spec['brand']}\n"
        f"- **Palette ({p['name']}):** `--bg: {p['bg']}`, `--surface: {p['surface']}`, `--ink: {p['ink']}`, `--accent: {p['accent']}`, `--accent-2: {p['accent_2']}`\n"
        f"- **Typography:** `{p['display_font']}` + `{p['serif_font']}` + `{p['mono_font']}`\n"
        f"- **Visual Craft:** Bespoke generative SVG exhibition plates with layered radial gradients and geometric linework.\n"
        f"- **GSAP Choreography:** Pinned horizontal scroll track (`ScrollTrigger`) with nested `containerAnimation` plate reveals.\n\n"
    )
    return {
        "id": spec["id"],
        "category": "gsap_horizontal_story",
        "palette": spec["palette"],
        "prompt": spec["prompt"],
        "response": header + f"```html\n{html}\n```",
    }


SHADER_SPECS = [
    {
        "id": "shader_noir_velvet_couture",
        "palette": "noir_velvet",
        "shader_type": "liquid_silk",
        "brand": "MAISON SÉLÈNE",
        "badge": "AUTUMN COUTURE · PARIS",
        "line1": "LIQUID VELVET",
        "line2": "In Motion",
        "copy": "A real-time GLSL liquid-silk shader canvas reacting to pointer flow, paired with champagne rose editorial typography and elastic GSAP micro-interactions.",
        "primary_cta": "Enter Atelier",
        "secondary_cta": "View Lookbook",
        "section_title": "Tactile Digital Craft",
        "prompt": "Create a luxury fashion atelier landing page with a custom Three.js GLSL liquid silk shader background, Noir Velvet & Champagne Rose colors, magnetic GSAP buttons, and animated bento cards.",
        "cards": [
            {"title": "Cursor-Reactive Silk", "desc": "Five-octave domain-warped fBM shader ripples organically as the viewer guides the pointer.", "tag": "GLSL fBM"},
            {"title": "Editorial Contrast", "desc": "High-contrast Bodoni Moda display serifs paired with warm champagne highlights.", "tag": "Typography"},
            {"title": "Elastic Micro-Motion", "desc": "Magnetic CTAs snap back with GSAP elastic physics and zero layout shift.", "tag": "GSAP 3.12"},
        ],
    },
    {
        "id": "shader_basalt_ev_launch",
        "palette": "basalt_amber",
        "shader_type": "contour_plasma",
        "brand": "VOLTAIC GT-01",
        "badge": "0–100 KM/H IN 1.9S",
        "line1": "FORGED BY",
        "line2": "Electric Torque",
        "copy": "High-voltage volcanic basalt and electric amber aesthetic driven by an animated aerodynamic contour shader and precision GSAP reveals.",
        "primary_cta": "Configure GT-01",
        "secondary_cta": "Aero Telemetry",
        "section_title": "Aerodynamic Telemetry",
        "prompt": "Build an electric hypercar launch page for Voltaic GT-01 using a Volcanic Basalt & Electric Amber palette, a real-time Three.js aerodynamic wave contour GLSL shader, and GSAP animations.",
        "cards": [
            {"title": "Active Downforce", "desc": "1,150 kg of peak aerodynamic load sculpted through real-time airflow visualization.", "tag": "Aero Shader"},
            {"title": "Tri-Motor Vectoring", "desc": "Independent rear torque allocation updates at 1,000 Hz for razor-sharp corner exit.", "tag": "1,420 HP"},
            {"title": "Carbon Monocoque", "desc": "Exposed matte weave chassis finished with electric amber brake calipers.", "tag": "1,380 KG"},
        ],
    },
    {
        "id": "shader_kyoto_tea_ceremony",
        "palette": "kyoto_lacquer",
        "shader_type": "liquid_silk",
        "brand": "KOTO MATCHA",
        "badge": "UJI SINGLE-CULTIVAR",
        "line1": "STILLNESS",
        "line2": "Woven in Gold",
        "copy": "Meditative Kyoto lacquer green and warm matcha gold rendered through slow-moving procedural ink currents and unhurried editorial motion.",
        "primary_cta": "Explore Harvest",
        "secondary_cta": "Ceremony Guide",
        "section_title": "Three Notes of Uji",
        "prompt": "Design a serene luxury Japanese tea brand website for Koto Matcha with a Kyoto Lacquer & Matcha Gold color palette, a slow-flowing Three.js GLSL shader hero, and refined GSAP animations.",
        "cards": [
            {"title": "Shade-Grown Tencha", "desc": "Twenty-one days beneath reed canopies elevate chlorophyll and sweet umami.", "tag": "First Flush"},
            {"title": "Granite Mill Grinding", "desc": "Slow stone rotation yields 30 grams per hour of luminous emerald powder.", "tag": "40g / hr"},
            {"title": "Kintsugi Gold Accents", "desc": "Hairline metallic borders and warm gold highlights honor wabi-sabi restraint.", "tag": "Craft"},
        ],
    },
    {
        "id": "shader_dusk_film_festival",
        "palette": "dusk_citrine",
        "shader_type": "contour_plasma",
        "brand": "SOLSTICE FILM",
        "badge": "ANNUAL CINEMA ARCHIVE",
        "line1": "CINEMA OF",
        "line2": "Golden Dusk",
        "copy": "Dusk plum and citrine gold contour waves evoke 35mm anamorphic lens flares, framing an independent film festival showcase.",
        "primary_cta": "View Program",
        "secondary_cta": "Book Passes",
        "section_title": "Curated Screenings",
        "prompt": "Create a film festival website for Solstice Film using a Dusk Plum & Citrine palette, animated Three.js GLSL contour waves, and GSAP mask-reveal typography.",
        "cards": [
            {"title": "35mm Restorations", "desc": "Archival prints projected with live orchestral accompaniment in dusk-lit amphitheaters.", "tag": "Celluloid"},
            {"title": "Directors' Dialogues", "desc": "Intimate post-screening conversations on color grading, sound design, and pacing.", "tag": "Live Talks"},
            {"title": "Spatial Sound Lab", "desc": "Dolby Atmos listening rooms showcasing experimental score compositions.", "tag": "Acoustics"},
        ],
    },
]

HORIZONTAL_SPECS = [
    {
        "id": "horiz_alabaster_museum",
        "palette": "alabaster_vermilion",
        "brand": "KUNSTHALLE NORD",
        "headline": "SWISS FORM &",
        "headline_em": "Vermilion Ink",
        "intro_sub": "Scroll horizontally through four archival plates examining Bauhaus geometry, asymmetric grids, and kinetic sculpture.",
        "outro": "Exhibition Open Through October.",
        "outro_sub": "Alabaster paper stock, vermilion ink, and precision GSAP horizontal pinning.",
        "prompt": "Build a museum exhibition storytelling website for Kunsthalle Nord using an Alabaster & Vermilion Ink light-mode palette, GSAP ScrollTrigger pinned horizontal scrolling, and bespoke generative SVG artwork.",
        "panels": [
            {"plate": "GRID", "title": "Asymmetric Tension", "body": "Swiss typographic grids liberate negative space so every headline lands with architectural clarity.", "meta": "1958 · ZURICH ARCHIVE"},
            {"plate": "COLOR", "title": "Vermilion as Signal", "body": "One disciplined vermilion accent against warm alabaster carries more visual authority than ten competing hues.", "meta": "PIGMENT · PR108"},
            {"plate": "MOTION", "title": "Pinned Horizontal Cadence", "body": "Vertical scroll translates seamlessly into gallery movement, mirroring the pace of walking past framed works.", "meta": "GSAP · CONTAINER ANIMATION"},
        ],
    },
    {
        "id": "horiz_brutalist_agency",
        "palette": "brutalist_acid",
        "brand": "KINETIC LABS",
        "headline": "NO SAFE",
        "headline_em": "Templates",
        "intro_sub": "A brutalist acid-lime and newsprint creative studio showcase engineered with razor-sharp borders and pinned GSAP scroll choreography.",
        "outro": "Let's Break the Grid Together.",
        "outro_sub": "Available for Q3/Q4 interactive launches and 3D brand worlds.",
        "prompt": "Design a bold brutalist creative agency portfolio for Kinetic Labs using a Brutalist Acid & Newsprint palette (warm off-white, pitch black, acid lime, signal red), GSAP pinned horizontal scroll, and custom SVG plates.",
        "panels": [
            {"plate": "IDENTITY", "title": "Loud Typography, Zero Fluff", "body": "Oversized Archivo Black headers collide with italic editorial serifs to create instant visual hierarchy.", "meta": "BRAND SYSTEMS"},
            {"plate": "WEBGL", "title": "Real-Time 3D Flagships", "body": "We replace static hero banners with interactive Three.js sculptures that reward curiosity at 60fps.", "meta": "THREE.JS + GLSL"},
            {"plate": "LAUNCH", "title": "Story-Driven Conversion", "body": "Every scroll milestone reveals product proof through choreographed motion rather than walls of text.", "meta": "GSAP SCROLLTRIGGER"},
        ],
    },
    {
        "id": "horiz_nordic_audio",
        "palette": "nordic_glacier",
        "brand": "FJORD ACOUSTICS",
        "headline": "PURE SOUND",
        "headline_em": "In Cold Air",
        "intro_sub": "Nordic glacier whites, deep fjord navy, and signal orange hardware accents presented in a precision horizontal product monograph.",
        "outro": "Engineered in Oslo. Heard Everywhere.",
        "outro_sub": "Reference studio monitors milled from recycled anodized aluminum.",
        "prompt": "Create a light-mode industrial design showcase for Fjord Acoustics using a Nordic Glacier & Signal Orange palette, GSAP horizontal ScrollTrigger gallery, and bespoke geometric SVG acoustic plates.",
        "panels": [
            {"plate": "WAVEGUIDE", "title": "Milled Aluminum Dispersion", "body": "CNC-carved acoustic waveguides eliminate cabinet diffraction across a 140-degree sweet spot.", "meta": "±0.8 dB FLAT"},
            {"plate": "TRANSDUCER", "title": "Beryllium Dome Tweeter", "body": "Featherweight rigidity delivers effortless transient response up to 42 kHz.", "meta": "42 KHZ CEILING"},
            {"plate": "INTERFACE", "title": "Tactile Signal-Orange Dial", "body": "A single weighted brass-core rotary encoder gives instant visual feedback in dim studios.", "meta": "ZERO LATENCY"},
        ],
    },
]
