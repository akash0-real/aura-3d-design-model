#!/usr/bin/env python3
"""AURA Evolutionary RSI (Recursive Self-Improvement) with Last-Will Post-Mortems.

Mechanics:
1. 100% Dynamic Brief Generator: combinatorially synthesizes 10,000+ unique unseen briefs
   (dynamic brand names x industry verticals x product formats x real Figma palettes).
2. Brutal Survival Arena:
   - Starts at `points = 2`, max `2` shots per brief.
   - PASS (`reward >= 90/100`, 0 anti-cheat vetoes): `+2` pts -> saved as certified GEM in `data/self_learned.jsonl`.
   - FAIL (`reward < 90/100` or any veto): `-3` pts.
3. Last-Will Post-Mortem ("Teach the Next Generation Before Dying"):
   - Whenever an agent fails a brief or is ELIMINATED (`points <= 0`), it gets one final
     reflection call to write a crisp 3-bullet post-mortem explaining *why* it died and
     exact rules for future agents.
   - Lessons are persisted in `data/graveyard_lessons.json` and dynamically injected into
     future runs so every dead generation makes the next generation stronger!
"""

import argparse
import json
import random
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from build_dataset import SYSTEM_PROMPT
from reward_model import score_candidate
from validate_dataset import extract_html, token_ngrams

BRAND_PREFIXES = [
    "Solis", "Kova", "Vektor", "Nuit", "Aether", "Helix", "Meridian", "Kinetix",
    "Oscilla", "Lumen", "Nord", "Forge", "Veloce", "Selene", "Null", "Prism",
    "Verdict", "Kuro", "Zestia", "Auralis", "Strata", "Cinder", "Tidal", "Sable",
]
BRAND_SUFFIXES = [
    "Labs", "Studio", "Estates", "Systems", "Atelier", "OS", "Collective",
    "Works", "Foundry", "Bio", "Sound", "Robotics", "Pictures", "Press", "Grid",
]
PRO_VERTICALS = [
    "fintech treasury & cashflow platform",
    "luxury coastal real estate brokerage",
    "Rust WebAssembly edge compiler",
    "grid-scale climate battery manufacturer",
    "computational protein design biotech lab",
    "enterprise legal contract intelligence SaaS",
    "minimalist residential architecture studio",
    "single-origin specialty coffee roaster",
    "autonomous warehouse robotics company",
    "architectural brass & glass lighting house",
    "B2B developer observability platform",
    "private aviation charter & logistics brand",
]
CRAZY_VERTICALS = [
    "sparkling yuzu & hibiscus botanical drink",
    "independent anamorphic film production studio",
    "interactive 3D spatial audio & synth lab",
    "carbon-fiber electric superbike launch",
    "autonomous lunar rover mission briefing",
    "avant-garde botanical extrait de parfum",
    "electronic arts & projection mapping festival",
    "limited-edition brutalist technical apparel drop",
    "kinetic sculpture & light museum exhibition",
    "modular analog synthesizer flagship launch",
    "deep-sea bioluminescent research expedition",
    "next-gen spatial computing headset reveal",
]
CRAZY_TECHNIQUES = [
    "Exploded view (scroll-driven 3D layered component separation with Three.js + scrubbed ScrollTrigger)",
    "Before/after hero (interactive pointer-driven split reveal over a Three.js GLSL canvas)",
    "Liquid distortion (custom Three.js GLSL domain-warped fluid displacement fragment shader)",
    "Venom button (gooey magnetic morphing CTA with SVG feColorMatrix filter + Three.js GLSL backdrop)",
    "Spiral gallery (3D curved orbital showcase in Three.js driven by Lenis + scrubbed ScrollTrigger)",
    "Particle portrait (GPU-animated THREE.Points interactive 3D particle wave/silhouette field)",
    "Image accordion (smooth flex-expanding visual showcase strips paired with Three.js GLSL shader canvas)",
    "ASCII animation (real-time procedural canvas/DOM ASCII shader paired with Three.js + Lenis scroll)",
    "3D parallax (pointer-reactive multi-plane Three.js depth tilt + scrubbed ScrollTrigger chapters)",
    "Dither explosion (ordered Bayer dither Three.js GLSL shader burst reacting to pointermove & scroll)",
]
SHOWCASE_PATTERNS = [
    "Photo row (horizontal scroll showcase with subtle parallax where clicking a project expands it while others dock below)",
    "Circle selector (pinned showcase section with a clock-like radial selector in the center)",
    "Hotel slider (smooth carousel where visual frames change height and typography animates in)",
    "Picture in picture (fullscreen showcase where both background and center inset transition with clip-path)",
    "Invisible page change (seamless parallax project list that expands smoothly into a full case study and returns)",
    "Thumbnail strip (fullscreen showcase with compact bottom-right navigation and subtle blur transition)",
    "Arc scroll (cards following a curved arc path, rotating slightly during horizontal scroll)",
]


def call_lm_studio(
    endpoint: str,
    messages: list[dict],
    temperature: float = 0.55,
    max_tokens: int = 2800,
    model: str | None = None,
) -> str:
    body = {
        "messages": messages,
        "temperature": temperature,
        "top_p": 0.9,
        "max_tokens": max_tokens,
    }
    if model:
        body["model"] = model
    payload = json.dumps(body).encode("utf-8")
    req = urllib.request.Request(endpoint, data=payload, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=480) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    return data["choices"][0]["message"]["content"]


def _sanitize_will(text: str) -> str:
    """Strip pink-elephant trigger phrases so injected Last Wills never cause the model to echo veto words."""
    for phrase in (
        "extracted tone", "real extracted", "verified sources", "across 4 modes",
        "TorusKnotGeometry", "codepen.io", "jsfiddle.net", "codesandbox.io",
    ):
        text = text.replace(phrase, "[banned-phrase]").replace(phrase.lower(), "[banned-phrase]")
    return text


def load_graveyard_lessons(data_dir: Path, limit: int = 5, mode: str | None = None) -> str:
    path = data_dir / "graveyard_lessons.json"
    if not path.exists():
        return ""
    lessons = json.loads(path.read_text(encoding="utf-8"))
    if mode:
        lessons = [item for item in lessons if item.get("mode") == mode]
    recent = lessons[-limit:]
    if not recent:
        return ""
    blocks = [
        f"- From eliminated `{item['slug']}` ({item['mode']}, score {item['score']}): {_sanitize_will(item['last_will'])}"
        for item in recent
    ]
    return f"\n\n### LESSONS FROM ELIMINATED {mode or ''} PREDECESSORS (OBEY THESE TO SURVIVE):\n" + "\n".join(blocks)


def record_last_will(endpoint: str, data_dir: Path, slug: str, mode: str, score: float, vetoes: list[str], feedback: list[str]) -> str:
    """Asks the dying agent for a concise post-mortem lesson before elimination."""
    prompt = (
        f"You were ELIMINATED on `{slug}` [{mode}] with score {score:.1f}/100.\n"
        f"Fatal vetoes: {vetoes or ['Score below 90/100']}\n"
        f"Missing points: {feedback}\n\n"
        "Before you die, write a brutal, concrete 3-bullet LAST WILL (max 70 words total) telling the next generation of AURA "
        "EXACTLY what code mistakes to avoid and how to guarantee >= 90/100 on shot 1."
    )
    try:
        will = call_lm_studio(
            endpoint,
            [
                {"role": "system", "content": "You are an eliminated AI designer writing a crisp technical post-mortem for your successor."},
                {"role": "user", "content": prompt},
            ],
            temperature=0.35,
            max_tokens=220,
        ).strip()
    except Exception:
        will = f"Avoid vetoes ({'; '.join(vetoes[:2])}); always include <header>, <nav>, >=4 <section>s, <footer>, and real motion."

    path = data_dir / "graveyard_lessons.json"
    lessons = json.loads(path.read_text(encoding="utf-8")) if path.exists() else []
    lessons.append({
        "ts": datetime.now(timezone.utc).isoformat(),
        "slug": slug,
        "mode": mode,
        "score": score,
        "vetoes": vetoes[:4],
        "last_will": will,
    })
    path.write_text(json.dumps(lessons[-60:], indent=2, ensure_ascii=False), encoding="utf-8")
    return will


def generate_dynamic_briefs(
    data_dir: Path,
    rounds: int,
    lead_mode: str = "PROFESSIONAL",
    only_mode: str | None = None,
) -> list[tuple[str, str, str]]:
    """Dynamically composes never-repeating briefs across brands, verticals, techniques, and Figma palettes."""
    figma = json.loads((data_dir / "figma_palettes.json").read_text(encoding="utf-8"))
    briefs = []
    other_mode = "CRAZY" if lead_mode == "PROFESSIONAL" else "PROFESSIONAL"
    for i in range(rounds):
        mode = only_mode if only_mode else (lead_mode if i % 2 == 0 else other_mode)
        brand = f"{random.choice(BRAND_PREFIXES)} {random.choice(BRAND_SUFFIXES)}"
        pal = random.choice(figma)
        slug = f"{brand.lower().replace(' ', '_')}_{random.randint(1000, 9999)}"

        if mode == "PROFESSIONAL":
            vertical = random.choice(PRO_VERTICALS)
            pattern = random.choice(SHOWCASE_PATTERNS)
            brief = (
                f"Build a complete end-to-end single-file HTML5 website (<header>, <nav> with 3 links, 4 semantic <section>s, <footer>) "
                f"for {brand}, a {vertical}. Use the {pal['name']} ({pal['mode_tone']}) real color palette "
                f"({pal['bg']}, {pal['surface']}, {pal['ink']}, {pal['accent']}, {pal['accent_2']}). "
                f"Apply default anti-slop craft: no tiny eyebrow label above <h1>, no italics, commanding oversized <h1> saying plainly what {brand} does, "
                f"one big focal visual, one clear action CTA button, asymmetric layout (break up matching cards) incorporating a {pattern}, "
                f"upfront transparent pricing or concrete named customer review (zero made-up AI stats), cut text in half, "
                f"2-3 purposeful GSAP entrances, responsive @media grid, and tactile :hover transitions."
            )
        else:
            vertical = random.choice(CRAZY_VERTICALS)
            tech = random.choice(CRAZY_TECHNIQUES)
            pattern = random.choice(SHOWCASE_PATTERNS)
            brief = (
                f"Go crazy and build a complete end-to-end single-file HTML5 flagship (<header>, <nav> with 3 links, 4 <section>s, <footer>) "
                f"for {brand}, a {vertical}. Feature a {tech} (NEVER TorusKnotGeometry!) paired with a {pattern}, "
                f"Lenis smooth scroll synced to gsap.ticker, scrubbed GSAP ScrollTrigger choreography, pointermove/resize reactivity, "
                f"and {pal['name']} colors ({pal['bg']}, {pal['surface']}, {pal['accent']}, {pal['accent_2']}). "
                f"No eyebrow badge above <h1>, no italics, plain bold headline, one clear CTA, asymmetric sections, zero made-up AI stats."
            )
        briefs.append((mode, slug, brief))
    return briefs


def load_existing_ngrams(data_dir: Path) -> list[set]:
    existing = []
    for name in ("train.jsonl", "val.jsonl", "self_learned.jsonl"):
        p = data_dir / name
        if not p.exists():
            continue
        for line in p.read_text(encoding="utf-8").splitlines():
            obj = json.loads(line)
            html = extract_html(obj["messages"][2]["content"])
            if html:
                existing.append(token_ngrams(html, n=5))
    return existing


def main() -> None:
    parser = argparse.ArgumentParser(description="AURA Evolutionary Last-Will RSI Loop")
    parser.add_argument("--endpoint", default="http://localhost:1234/v1/chat/completions")
    parser.add_argument("--min-reward", type=float, default=90.0)
    parser.add_argument("--max-shots", type=int, default=2)
    parser.add_argument("--start-points", type=int, default=2)
    parser.add_argument("--rounds", type=int, default=6)
    parser.add_argument("--generations", type=int, default=1, help="Number of evolutionary generations (each spawns with fresh points + prior Last Wills)")
    parser.add_argument("--mode", choices=["both", "crazy", "professional"], default="both")
    parser.add_argument("--model", default="aura-qwen2.5-coder-7b")
    args = parser.parse_args()

    data_dir = Path(__file__).resolve().parent / "data"
    out_sft = data_dir / "self_learned.jsonl"
    out_dpo = data_dir / "dpo_pairs.jsonl"
    hist_path = data_dir / "reward_history.json"
    existing_ngrams = load_existing_ngrams(data_dir)
    history = json.loads(hist_path.read_text(encoding="utf-8")) if hist_path.exists() else []

    only_mode = None if args.mode == "both" else args.mode.upper()
    accepted, dpo_logged = 0, 0
    for gen in range(1, args.generations + 1):
        points = args.start_points
        lead_mode = "CRAZY" if gen % 2 == 1 else "PROFESSIONAL"
        briefs = generate_dynamic_briefs(data_dir, args.rounds, lead_mode=lead_mode, only_mode=only_mode)
        print(f"\n================ GENERATION {gen}/{args.generations} ================")
        print(f"[EVOLUTIONARY RSI] Points={points} | Pass=+2 (>= {args.min_reward:.0f}/100) | Fail=-3 | MaxShots={args.max_shots}")

        for mode, slug, brief in briefs:
            if points <= 0:
                print(f"\n[GEN {gen} ELIMINATED] Points={points} <= 0. Passing Last Wills to Generation {gen + 1}...")
                break

            graveyard_ctx = load_graveyard_lessons(data_dir, limit=4, mode=mode)
            print(f"\n=== Gen {gen} Brief: {slug} [{mode}] | Survival Points: {points} ===")
            messages = [
                {"role": "system", "content": SYSTEM_PROMPT + graveyard_ctx},
                {"role": "user", "content": brief},
            ]

            best_reply, best_rb = None, None
            worst_reply, worst_rb = None, None
            passed = False

            for shot in range(1, args.max_shots + 1):
                try:
                    reply = call_lm_studio(args.endpoint, messages, temperature=0.6 if shot == 1 else 0.4, model=args.model)
                except Exception as exc:
                    print(f"  [ERROR] Cannot reach LM Studio at {args.endpoint}: {exc}")
                    hist_path.write_text(json.dumps(history, indent=2), encoding="utf-8")
                    return

                html = extract_html(reply)
                rb = score_candidate(html, mode, existing_ngrams, full_reply=reply)
                print(f"  Shot {shot}/{args.max_shots}: {rb.summary()}")

                if best_rb is None or rb.total > best_rb.total:
                    best_reply, best_rb = reply, rb
                if worst_rb is None or rb.total < worst_rb.total:
                    worst_reply, worst_rb = reply, rb

                if rb.total >= args.min_reward and not rb.veto_errors:
                    passed = True
                    break

                critique = [f"- [VETO] {e}" for e in rb.veto_errors] + [f"- [BOOST] {f}" for f in rb.feedback]
                messages.append({"role": "assistant", "content": reply})
                messages.append({
                    "role": "user",
                    "content": (
                        f"SHOT {shot} FAILED ({rb.summary()} — need >= {args.min_reward:.0f}/100, 0 vetoes). "
                        "FINAL SHOT before elimination (-3 pts). Fix EVERY item below and output ONLY Art Direction + complete runnable ```html ... ```:\n"
                        + "\n".join(critique)
                    ),
                })

            if passed and best_rb and best_reply:
                points += 2
                print(f"  [GEM ACCEPTED! +2 pts -> {points} pts] Score: {best_rb.total:.1f}/100")
                tagged = f"<!-- SOURCE: url=self-learned://{slug} domain=self-learned.{slug} mode={mode} reward={best_rb.total} -->\n{best_reply}"
                with out_sft.open("a", encoding="utf-8") as f:
                    f.write(json.dumps({
                        "messages": [
                            {"role": "system", "content": SYSTEM_PROMPT},
                            {"role": "user", "content": brief},
                            {"role": "assistant", "content": tagged},
                        ]
                    }, ensure_ascii=False) + "\n")
                existing_ngrams.append(token_ngrams(extract_html(best_reply), n=5))
                accepted += 1
                if worst_rb and worst_reply and (best_rb.total - worst_rb.total) >= 15.0:
                    with out_dpo.open("a", encoding="utf-8") as f:
                        f.write(json.dumps({
                            "prompt": brief, "chosen": tagged, "rejected": worst_reply,
                            "chosen_reward": best_rb.total, "rejected_reward": worst_rb.total, "mode": mode,
                        }, ensure_ascii=False) + "\n")
                    dpo_logged += 1
            else:
                points -= 3
                score_val = best_rb.total if best_rb else 0.0
                print(f"  [FAILED! -3 pts -> {points} pts] Asking dying agent for Last Will post-mortem...")
                will = record_last_will(
                    args.endpoint, data_dir, slug, mode, score_val,
                    best_rb.veto_errors if best_rb else ["Empty output"],
                    best_rb.feedback if best_rb else [],
                )
                print(f"  [LAST WILL SAVED]: {will[:240]}")

            history.append({
                "ts": datetime.now(timezone.utc).isoformat(),
                "gen": gen, "slug": slug, "mode": mode,
                "best_reward": best_rb.total if best_rb else 0.0,
                "passed": passed, "survival_points_after": points,
            })
            hist_path.write_text(json.dumps(history, indent=2), encoding="utf-8")

    print(f"\n[ALL GENERATIONS COMPLETE] Gems={accepted} | DPO Pairs={dpo_logged}")


if __name__ == "__main__":
    main()
