#!/usr/bin/env python3
"""AURA Survival-Points Recursive Self-Learning (STaR + DPO + Brutal +2/-3 Elimination).

Survival Mechanics:
- Starts with `points = 2` (2 shots before going out!).
- Each brief gets at most `2` shots (`--max-shots 2`).
- PASS (`reward >= 90.0/100` AND 0 anti-cheat vetoes): `+2` survival points -> saved as a GEM!
- FAIL (`reward < 90.0/100` OR any veto/cheat): `-3` survival points + logged as rejected DPO sample.
- If `points <= 0`: ELIMINATED — loop halts immediately so weak checkpoints can't pollute the dataset!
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

INDUSTRIES = [
    ("PROFESSIONAL", "treasury_os", "fintech treasury & liquidity platform", "Meridian"),
    ("PROFESSIONAL", "coastal_realty", "luxury coastal real estate agency", "Solis Estates"),
    ("PROFESSIONAL", "edge_compiler", "Rust edge WebAssembly compiler", "ForgeRT"),
    ("PROFESSIONAL", "climate_grid", "Nordic grid-scale battery company", "NordCell"),
    ("PROFESSIONAL", "biotech_lab", "computational protein design lab", "HelixBio"),
    ("PROFESSIONAL", "legal_ai", "enterprise contract intelligence SaaS", "VerdictOS"),
    ("PROFESSIONAL", "arch_studio", "minimalist residential architecture firm", "Kova Architects"),
    ("PROFESSIONAL", "roastery", "single-origin specialty coffee roaster", "Kuro Coffee"),
    ("PROFESSIONAL", "robotics_ind", "autonomous warehouse robotics startup", "Vektor Robotics"),
    ("PROFESSIONAL", "lighting_des", "architectural brass & glass lighting house", "Lumen Atelier"),
    ("CRAZY", "botanical_soda", "sparkling yuzu & hibiscus botanical drink", "Zestia"),
    ("CRAZY", "cinema_house", "independent anamorphic film production studio", "Solis Pictures"),
    ("CRAZY", "spatial_audio", "interactive 3D spatial sound & synth lab", "Kinetix Sound"),
    ("CRAZY", "ev_moto", "carbon-fiber electric superbike launch", "Veloce X1"),
    ("CRAZY", "lunar_rover", "autonomous lunar exploration mission", "Selene IX"),
    ("CRAZY", "perfume_house", "avant-garde botanical extrait de parfum", "Nuit Verte"),
    ("CRAZY", "music_fest", "electronic arts & projection festival", "Prismatica 26"),
    ("CRAZY", "streetwear", "limited-edition brutalist technical apparel drop", "Nullform"),
    ("CRAZY", "museum_exhibit", "kinetic sculpture & light museum exhibition", "Kunsthalle Zero"),
    ("CRAZY", "analog_synth", "modular analog synthesizer flagship launch", "Oscilla 08"),
]


def generate_dynamic_briefs(data_dir: Path, rounds: int) -> list[tuple[str, str, str]]:
    """Dynamically synthesizes fresh, non-repeating test briefs paired with real Figma palettes."""
    figma = json.loads((data_dir / "figma_palettes.json").read_text(encoding="utf-8"))
    hist_path = data_dir / "reward_history.json"
    used_slugs = set()
    if hist_path.exists():
        for h in json.loads(hist_path.read_text(encoding="utf-8")):
            if h.get("passed"):
                used_slugs.add(h.get("slug", ""))

    pool = [item for item in INDUSTRIES if item[1] not in used_slugs] or list(INDUSTRIES)
    random.shuffle(pool)

    # Alternate PROFESSIONAL and CRAZY dynamically
    pros = [x for x in pool if x[0] == "PROFESSIONAL"]
    crazys = [x for x in pool if x[0] == "CRAZY"]
    selected = []
    while len(selected) < rounds and (pros or crazys):
        if pros:
            selected.append(pros.pop(0))
        if len(selected) < rounds and crazys:
            selected.append(crazys.pop(0))

    briefs = []
    for mode, base_slug, industry, brand in selected:
        pal = random.choice(figma)
        run_slug = f"{base_slug}_{random.randint(100, 999)}"
        if mode == "PROFESSIONAL":
            styles = [
                f"Build a complete end-to-end single-file HTML5 company website (header, nav, 4 semantic sections, footer) for {brand}, a {industry}. Use a {pal['name']} ({pal['mode_tone']}) palette ({pal['bg']}, {pal['surface']}, {pal['accent']}, {pal['accent_2']}), 2-3 subtle GSAP entrances, and crisp hover transitions.",
                f"Design a high-trust product website from navbar to footer for {brand} ({industry}). Use {pal['bg']} background, {pal['accent']} primary accent, responsive CSS Grid, 4 sections, and restrained tactile micro-motion (2-3 GSAP calls max).",
            ]
        else:
            styles = [
                f"Go crazy and build a complete end-to-end 4-section + footer single-file HTML5 experience for {brand} ({industry}). Use a custom Three.js GLSL shader or GPU THREE.Points particle wave field (NO TorusKnotGeometry!), Lenis smooth scroll, scrubbed GSAP ScrollTrigger, pointermove interactivity, and {pal['name']} colors ({pal['bg']}, {pal['accent']}, {pal['accent_2']}).",
                f"Create an Awwwards-caliber end-to-end flagship (header, nav, 4 sections, footer) for {brand} ({industry}) featuring sticky scroll-over curtains or custom WebGL shaders, Lenis + scrubbed GSAP ScrollTrigger, and vibrant {pal['name']} tones ({pal['bg']} / {pal['accent']}).",
            ]
        briefs.append((mode, run_slug, random.choice(styles)))
    return briefs


def call_lm_studio(endpoint: str, messages: list[dict], temperature: float = 0.55) -> str:
    payload = json.dumps({
        "messages": messages,
        "temperature": temperature,
        "top_p": 0.9,
        "max_tokens": 2800,
    }).encode("utf-8")
    req = urllib.request.Request(endpoint, data=payload, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=480) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    return data["choices"][0]["message"]["content"]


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
    parser = argparse.ArgumentParser(description="AURA Brutal +2/-3 Survival Self-Learning")
    parser.add_argument("--endpoint", default="http://localhost:1234/v1/chat/completions")
    parser.add_argument("--min-reward", type=float, default=90.0, help="Gem-only pass bar (default 90/100)")
    parser.add_argument("--max-shots", type=int, default=2, help="Max 2 shots per brief before elimination")
    parser.add_argument("--start-points", type=int, default=2, help="Starting survival points (pass +2, fail -3)")
    parser.add_argument("--rounds", type=int, default=6)
    args = parser.parse_args()

    data_dir = Path(__file__).resolve().parent / "data"
    out_sft = data_dir / "self_learned.jsonl"
    out_dpo = data_dir / "dpo_pairs.jsonl"
    hist_path = data_dir / "reward_history.json"
    existing_ngrams = load_existing_ngrams(data_dir)
    history = json.loads(hist_path.read_text(encoding="utf-8")) if hist_path.exists() else []

    points = args.start_points
    accepted, dpo_logged = 0, 0
    briefs = generate_dynamic_briefs(data_dir, args.rounds)
    print(f"[SURVIVAL START] Points={points} | Pass=+2 (>= {args.min_reward:.0f}/100) | Fail=-3 | MaxShots={args.max_shots} | DynamicBriefs={len(briefs)}")

    for mode, slug, brief in briefs:
        if points <= 0:
            print(f"\n[ELIMINATED] Survival points dropped to {points} <= 0. Halting run—retrain model before next attempt!")
            break

        print(f"\n=== Brief: {slug} [{mode}] | Survival Points: {points} ===")
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": brief},
        ]

        best_reply, best_rb = None, None
        worst_reply, worst_rb = None, None
        passed = False

        for shot in range(1, args.max_shots + 1):
            try:
                reply = call_lm_studio(args.endpoint, messages, temperature=0.6 if shot == 1 else 0.4)
            except Exception as exc:
                print(f"  [ERROR] Cannot reach LM Studio at {args.endpoint}: {exc}")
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
                    "This is your FINAL shot before elimination (-3 points). Fix EVERY item below and return ONLY Art Direction + complete runnable ```html ... ```:\n"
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
            print(f"  [FAILED! -3 pts -> {points} pts] Best was {best_rb.total if best_rb else 0:.1f}/100")

        history.append({
            "ts": datetime.now(timezone.utc).isoformat(),
            "slug": slug, "mode": mode,
            "best_reward": best_rb.total if best_rb else 0.0,
            "passed": passed, "survival_points_after": points,
        })

    hist_path.write_text(json.dumps(history, indent=2), encoding="utf-8")
    print(f"\n[SURVIVAL END] Final Points={points} | Gems Accepted={accepted} | DPO Pairs={dpo_logged}")


if __name__ == "__main__":
    main()
