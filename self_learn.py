#!/usr/bin/env python3
"""AURA Reward-Guided Recursive Self-Learning Loop (STaR + DPO Pair Harvester).

How it works:
1. Prompts your local AURA model via LM Studio (`http://localhost:1234/v1/chat/completions`).
2. Grades every candidate with `reward_model.score_candidate()` (0-100 multi-axis reward).
3. If reward < `--min-reward` (default 80/100) or any hard QA veto fires, feeds the exact
   numeric breakdown + critique back to AURA for up to `--max-repairs` self-improvement rounds.
4. Accepts ONLY high-reward (>= 80/100) unique candidates into `data/self_learned.jsonl`.
5. Whenever AURA improves from a rejected attempt to a passing high-reward attempt, ALSO logs
   a `{prompt, chosen, rejected, chosen_reward, rejected_reward}` pair into `data/dpo_pairs.jsonl`
   for future DPO/ORPO preference training, and tracks progress in `data/reward_history.json`!
"""

import argparse
import json
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from build_dataset import SYSTEM_PROMPT
from reward_model import score_candidate
from validate_dataset import extract_html, token_ngrams

SELF_LEARN_BRIEFS = [
    ("PROFESSIONAL", "fintech_treasury", "Build a complete scrollable 4-section company website for a modern treasury & cashflow platform called Meridian. Deep obsidian-navy and warm amber accents, max 2 subtle animations, single HTML5 file."),
    ("CRAZY", "botanical_soda", "Go crazy and build a complete 4-section single-file HTML5 storytelling website for a sparkling yuzu & hibiscus botanical drink called Zestia. Use a custom Three.js GLSL liquid shader or 3D particle wave field (NO TorusKnotGeometry!), Lenis smooth scroll, GSAP ScrollTrigger, and vibrant non-generic colors."),
    ("PROFESSIONAL", "climate_hardware", "Create a crisp light-mode product website for a Nordic grid-scale battery company called NordCell. Warm alabaster, slate navy, signal orange accents, 4 semantic sections, max 2 subtle animations, single HTML5 file."),
    ("CRAZY", "orbital_cinema", "Build an insane 4-section interactive film studio showcase called Solis Pictures with sticky scroll-over curtain chapters, mix-blend-mode navigation, Lenis + GSAP ScrollTrigger depth scaling, and cinema noir + vermilion colors in a single HTML5 file."),
    ("PROFESSIONAL", "ai_compiler", "Design a clean developer infrastructure website for a Rust-based edge compiler called ForgeRT. Charcoal ink, emerald highlights, 4 clear sections (hero, metrics, bento architecture, CTA), max 2 subtle animations, single HTML5 file."),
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
    parser = argparse.ArgumentParser(description="AURA Reward-Guided Recursive Self-Learning")
    parser.add_argument("--endpoint", default="http://localhost:1234/v1/chat/completions")
    parser.add_argument("--min-reward", type=float, default=80.0, help="Minimum 0-100 reward to accept into training set")
    parser.add_argument("--max-repairs", type=int, default=3)
    parser.add_argument("--rounds", type=int, default=len(SELF_LEARN_BRIEFS))
    args = parser.parse_args()

    data_dir = Path(__file__).resolve().parent / "data"
    out_sft = data_dir / "self_learned.jsonl"
    out_dpo = data_dir / "dpo_pairs.jsonl"
    hist_path = data_dir / "reward_history.json"
    existing_ngrams = load_existing_ngrams(data_dir)

    history = json.loads(hist_path.read_text(encoding="utf-8")) if hist_path.exists() else []
    accepted, dpo_logged = 0, 0

    for mode, slug, brief in SELF_LEARN_BRIEFS[: args.rounds]:
        print(f"\n=== Reward Self-Learning: {slug} [{mode}] (target >= {args.min_reward:.0f}/100) ===")
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": brief},
        ]

        best_reply, best_rb = None, None
        worst_reply, worst_rb = None, None

        for attempt in range(1, args.max_repairs + 1):
            try:
                reply = call_lm_studio(args.endpoint, messages, temperature=0.65 if attempt == 1 else 0.45)
            except Exception as exc:
                print(f"  [ERROR] Cannot reach LM Studio at {args.endpoint}: {exc}")
                print("  Start LM Studio -> Developer -> Start Server (port 1234) and re-run.")
                return

            html = extract_html(reply)
            rb = score_candidate(html, mode, existing_ngrams)
            print(f"  Attempt {attempt}: {rb.summary()}")

            if best_rb is None or rb.total > best_rb.total:
                best_reply, best_rb = reply, rb
            if worst_rb is None or rb.total < worst_rb.total:
                worst_reply, worst_rb = reply, rb

            if rb.total >= args.min_reward and not rb.veto_errors:
                print(f"  [ACCEPTED] Passed threshold ({rb.total:.1f} >= {args.min_reward:.0f})!")
                break

            critique_lines = [f"- [VETO] {e}" for e in rb.veto_errors] + [f"- [BOOST] {f}" for f in rb.feedback]
            messages.append({"role": "assistant", "content": reply})
            messages.append({
                "role": "user",
                "content": (
                    f"Reward Score: {rb.summary()} (target >= {args.min_reward:.0f}/100).\n"
                    "Fix every VETO and apply the BOOST improvements below, then return ONLY the upgraded Art Direction + complete runnable ```html ... ``` file:\n"
                    + "\n".join(critique_lines)
                ),
            })

        history.append({
            "ts": datetime.now(timezone.utc).isoformat(),
            "slug": slug,
            "mode": mode,
            "best_reward": best_rb.total if best_rb else 0.0,
            "worst_reward": worst_rb.total if worst_rb else 0.0,
            "accepted": bool(best_rb and best_rb.total >= args.min_reward and not best_rb.veto_errors),
        })

        if best_rb and best_rb.total >= args.min_reward and not best_rb.veto_errors and best_reply:
            tagged_best = f"<!-- SOURCE: url=self-learned://{slug} domain=self-learned.{slug} mode={mode} reward={best_rb.total} -->\n{best_reply}"
            rec = {
                "messages": [
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": brief},
                    {"role": "assistant", "content": tagged_best},
                ]
            }
            with out_sft.open("a", encoding="utf-8") as f:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            existing_ngrams.append(token_ngrams(extract_html(best_reply), n=5))
            accepted += 1

            # Log DPO preference pair whenever self-repair meaningfully improved the reward
            if worst_rb and worst_reply and (best_rb.total - worst_rb.total) >= 15.0:
                dpo_rec = {
                    "prompt": brief,
                    "chosen": tagged_best,
                    "rejected": worst_reply,
                    "chosen_reward": best_rb.total,
                    "rejected_reward": worst_rb.total,
                    "mode": mode,
                }
                with out_dpo.open("a", encoding="utf-8") as f:
                    f.write(json.dumps(dpo_rec, ensure_ascii=False) + "\n")
                dpo_logged += 1
        else:
            print(f"  [REJECTED] Best reward {best_rb.total if best_rb else 0:.1f}/100 < {args.min_reward:.0f}.")

    hist_path.write_text(json.dumps(history, indent=2), encoding="utf-8")
    print(f"\n[DONE] Accepted SFT: {accepted} -> {out_sft} | DPO preference pairs: {dpo_logged} -> {out_dpo}")


if __name__ == "__main__":
    main()
