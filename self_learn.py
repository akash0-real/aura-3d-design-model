#!/usr/bin/env python3
"""AURA Recursive Self-Learning Loop (STaR / Rejection-Sampling Critique-Repair).

How it works:
1. Calls your local AURA model via LM Studio's OpenAI-compatible server (`http://localhost:1234/v1/chat/completions`).
2. Prompts AURA with fresh, unseen real-world design briefs (PROFESSIONAL & CRAZY modes).
3. Runs `validate_html_candidate()` (strict HTML5, >=3 sections, zero TorusKnot clichés,
   zero hallucinated imports, valid Three.js/GSAP, <50% Jaccard similarity against existing dataset).
4. If AURA fails ANY check, feeds the exact validator errors back to AURA for up to 3 self-repair rounds.
5. Saves ONLY 100%-passing, unique, self-repaired examples into `data/self_learned.jsonl`,
   which `build_dataset.py` automatically merges into `data/train.jsonl` for the next training round!

Usage:
  1. In LM Studio -> Developer tab -> Start Server (port 1234) with AURA-v3-7B loaded.
  2. Run: python3 self_learn.py --rounds 6
  3. Rebuild & verify: python3 build_dataset.py && python3 validate_dataset.py
"""

import argparse
import json
import urllib.request
from pathlib import Path

from build_dataset import SYSTEM_PROMPT
from validate_dataset import MAX_JACCARD, extract_html, jaccard, token_ngrams, validate_html_candidate

SELF_LEARN_BRIEFS = [
    ("PROFESSIONAL", "fintech_treasury", "Build a complete scrollable 4-section company website for a modern treasury & cashflow platform called Meridian. Deep obsidian-navy and warm amber accents, max 2 subtle animations, single HTML5 file."),
    ("CRAZY", "botanical_soda", "Go crazy and build a complete 4-section single-file HTML5 storytelling website for a sparkling yuzu & hibiscus botanical drink called Zestia. Use a custom Three.js GLSL liquid shader or 3D particle wave field (NO TorusKnotGeometry!), Lenis smooth scroll, GSAP ScrollTrigger, and vibrant non-generic colors."),
    ("PROFESSIONAL", "climate_hardware", "Create a crisp light-mode product website for a Nordic grid-scale battery company called NordCell. Warm alabaster, slate navy, signal orange accents, at least 3 semantic sections, max 2 subtle animations, single HTML5 file."),
    ("CRAZY", "orbital_cinema", "Build an insane 4-section interactive film studio showcase called Solis Pictures with sticky scroll-over curtain chapters, mix-blend-mode navigation, Lenis + GSAP ScrollTrigger depth scaling, and cinema noir + vermilion colors in a single HTML5 file."),
    ("PROFESSIONAL", "ai_compiler", "Design a clean developer infrastructure website for a Rust-based edge compiler called ForgeRT. Charcoal ink, emerald highlights, 4 clear sections (hero, metrics, bento architecture, footer), max 2 subtle animations, single HTML5 file."),
    ("CRAZY", "sonic_atelier", "Create a wild Awwwards-level interactive spatial audio showcase called Kinetix Sound using a custom Three.js WebGL GLSL wave shader + GSAP pinned horizontal exhibition gallery (NO TorusKnotGeometry!), single HTML5 file."),
]


def call_lm_studio(endpoint: str, messages: list[dict], temperature: float = 0.6) -> str:
    payload = json.dumps({
        "messages": messages,
        "temperature": temperature,
        "top_p": 0.9,
        "max_tokens": 4096,
    }).encode("utf-8")
    req = urllib.request.Request(endpoint, data=payload, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=240) as resp:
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
    parser = argparse.ArgumentParser(description="AURA Recursive Self-Learning Loop")
    parser.add_argument("--endpoint", default="http://localhost:1234/v1/chat/completions")
    parser.add_argument("--max-repairs", type=int, default=3)
    parser.add_argument("--rounds", type=int, default=len(SELF_LEARN_BRIEFS))
    args = parser.parse_args()

    data_dir = Path(__file__).resolve().parent / "data"
    out_path = data_dir / "self_learned.jsonl"
    existing_ngrams = load_existing_ngrams(data_dir)

    accepted = 0
    for mode, slug, brief in SELF_LEARN_BRIEFS[: args.rounds]:
        print(f"\n=== Self-Learning Brief: {slug} [{mode}] ===")
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": brief},
        ]

        passed_reply = None
        for attempt in range(1, args.max_repairs + 1):
            try:
                reply = call_lm_studio(args.endpoint, messages, temperature=0.6 if attempt == 1 else 0.45)
            except Exception as exc:
                print(f"  [ERROR] Could not reach LM Studio at {args.endpoint}: {exc}")
                print("  Start LM Studio -> Developer -> Start Server (port 1234) and re-run.")
                return

            html = extract_html(reply)
            errors = validate_html_candidate(html, mode)

            # Check uniqueness against all existing training/val/self-learned samples
            cand_ngrams = token_ngrams(html, n=5)
            if cand_ngrams:
                max_sim = max((jaccard(cand_ngrams, ex) for ex in existing_ngrams), default=0.0)
                if max_sim >= MAX_JACCARD:
                    errors.append(f"Too similar to existing dataset sample ({max_sim:.1%} >= {MAX_JACCARD:.0%}); redesign with a distinct layout & palette.")

            if not errors:
                print(f"  [PASS on attempt {attempt}] Accepted into self-learning dataset!")
                passed_reply = (
                    f"<!-- SOURCE: url=self-learned://{slug} domain=self-learned.{slug} mode={mode} -->\n"
                    f"{reply}"
                )
                existing_ngrams.append(cand_ngrams)
                break

            print(f"  [ATTEMPT {attempt} REJECTED] {len(errors)} issues -> feeding critique back to AURA:")
            for e in errors:
                print(f"    - {e}")

            messages.append({"role": "assistant", "content": reply})
            messages.append({
                "role": "user",
                "content": (
                    "Your output FAILED strict QA validation for these exact reasons:\n"
                    + "\n".join(f"- {e}" for e in errors)
                    + "\n\nFix EVERY issue above and return ONLY the corrected Art Direction + complete runnable ```html ... ``` file."
                ),
            })

        if passed_reply:
            rec = {
                "messages": [
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": brief},
                    {"role": "assistant", "content": passed_reply},
                ]
            }
            with out_path.open("a", encoding="utf-8") as f:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            accepted += 1
        else:
            print(f"  [DROPPED] {slug} did not pass strict QA within {args.max_repairs} repair attempts.")

    print(f"\n[SUMMARY] Accepted {accepted}/{min(args.rounds, len(SELF_LEARN_BRIEFS))} self-learned samples -> {out_path}")


if __name__ == "__main__":
    main()
