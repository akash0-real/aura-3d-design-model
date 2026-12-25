#!/usr/bin/env python3
"""Overnight Continuous Evolutionary Last-Will RSI Runner (runs until 09:00 AM local time).

- Forces pure standalone HTML5/CSS/JS output (explicitly bans agent skills, REA, MCP, CodePen).
- Prominently injects the sharpest Last-Will lessons from `data/graveyard_lessons.json`
  into BOTH the system prompt and user brief so every new generation genuinely learns from
  fallen predecessors.
- Runs continuous generations (`start=2 pts`, `pass >= 90/100 = +2 pts`, `fail = -3 pts`, max 2 shots)
  until the target local hour (default 09:00 AM).
- Auto-harvests `>= 90/100` gems into `data/self_learned.jsonl`, DPO pairs into `data/dpo_pairs.jsonl`,
  and live progress into `data/overnight_report.json`.
"""

import argparse
import json
import time
from datetime import datetime, timezone
from pathlib import Path

from build_dataset import SYSTEM_PROMPT
from reward_model import score_candidate
from self_learn import (
    call_lm_studio,
    generate_dynamic_briefs,
    load_existing_ngrams,
    load_graveyard_lessons,
    record_last_will,
)
from validate_dataset import extract_html, token_ngrams

PURE_CODE_GUARD = (
    "\n\nSTRICT GUARDRAILS:\n"
    "- NEVER mention, invoke, or reference any external agent skills, REA, MCP tools, or CodePen/JSFiddle links.\n"
    "- Output ONLY pure, standalone, immediately runnable HTML5 + CSS + JS.\n"
    "- Every single page MUST have <header>, <nav>, >= 4 semantic <section>s, and <footer>.\n"
    "- In PROFESSIONAL mode: include 2-3 GSAP reveals AND >= 2 tactile CSS :hover states with transition: properties.\n"
    "- In CRAZY mode: include custom Three.js GLSL ShaderMaterial or GPU THREE.Points (NEVER TorusKnotGeometry!), Lenis smooth scroll, scrubbed GSAP ScrollTrigger, and pointermove/resize handlers.\n"
)


def past_stop_time(stop_hour: int, stop_minute: int) -> bool:
    now = datetime.now()
    # Overnight window: if we started after midnight (00:00..08:59), stop once now >= 09:00
    return (now.hour > stop_hour) or (now.hour == stop_hour and now.minute >= stop_minute)


def main() -> None:
    parser = argparse.ArgumentParser(description="Overnight Continuous Last-Will RSI until 09:00 AM")
    parser.add_argument("--endpoint", default="http://localhost:1234/v1/chat/completions")
    parser.add_argument("--min-reward", type=float, default=90.0)
    parser.add_argument("--max-shots", type=int, default=2)
    parser.add_argument("--start-points", type=int, default=2)
    parser.add_argument("--stop-hour", type=int, default=9)
    parser.add_argument("--stop-minute", type=int, default=0)
    args = parser.parse_args()

    data_dir = Path(__file__).resolve().parent / "data"
    out_sft = data_dir / "self_learned.jsonl"
    out_dpo = data_dir / "dpo_pairs.jsonl"
    hist_path = data_dir / "reward_history.json"
    report_path = data_dir / "overnight_report.json"

    existing_ngrams = load_existing_ngrams(data_dir)
    history = json.loads(hist_path.read_text(encoding="utf-8")) if hist_path.exists() else []

    gen = 0
    total_gems = 0
    total_dpo = 0
    total_briefs = 0
    best_score_seen = 0.0
    started_at = datetime.now().isoformat()

    print(
        f"[OVERNIGHT RSI STARTED] {started_at} | Stop at {args.stop_hour:02d}:{args.stop_minute:02d} local | "
        f"Bar>={args.min_reward:.0f}/100 | +2/-3 Survival | MaxShots={args.max_shots}"
    )

    while not past_stop_time(args.stop_hour, args.stop_minute):
        gen += 1
        points = args.start_points
        briefs = generate_dynamic_briefs(data_dir, rounds=6)
        print(f"\n================ OVERNIGHT GEN {gen} ({datetime.now().strftime('%H:%M:%S')}) ================")

        for mode, slug, brief in briefs:
            if past_stop_time(args.stop_hour, args.stop_minute):
                print(f"[STOP TIME REACHED] {datetime.now().strftime('%H:%M:%S')} — stopping cleanly.")
                break
            if points <= 0:
                print(f"[GEN {gen} ELIMINATED] Points={points} <= 0 -> spawning Gen {gen + 1} with updated Last Wills...")
                break

            total_briefs += 1
            graveyard_ctx = load_graveyard_lessons(data_dir, limit=5)
            user_brief = (
                f"{brief}\n\n"
                f"MANDATORY CHECKLIST FROM FALLEN PREDECESSORS (READ & OBEY):{graveyard_ctx or ' Always include <header>, <nav>, >=4 <section>s, <footer>, and real motion.'}"
            )
            print(f"\n--- Gen {gen} | {slug} [{mode}] | Points: {points} ---")
            messages = [
                {"role": "system", "content": SYSTEM_PROMPT + PURE_CODE_GUARD + graveyard_ctx},
                {"role": "user", "content": user_brief},
            ]

            best_reply, best_rb = None, None
            worst_reply, worst_rb = None, None
            passed = False

            for shot in range(1, args.max_shots + 1):
                try:
                    reply = call_lm_studio(args.endpoint, messages, temperature=0.58 if shot == 1 else 0.38, max_tokens=2800)
                except Exception as exc:
                    print(f"  [WARN] LM Studio call failed ({exc}); backing off 15s...")
                    time.sleep(15)
                    continue

                html = extract_html(reply)
                rb = score_candidate(html, mode, existing_ngrams, full_reply=reply)
                print(f"  Shot {shot}/{args.max_shots}: {rb.summary()}")
                if rb.veto_errors:
                    print(f"    Vetoes: {rb.veto_errors[:3]}")

                if best_rb is None or rb.total > best_rb.total:
                    best_reply, best_rb = reply, rb
                if worst_rb is None or rb.total < worst_rb.total:
                    worst_reply, worst_rb = reply, rb
                best_score_seen = max(best_score_seen, rb.total)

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
                total_gems += 1
                print(f"  [GEM #{total_gems} ACCEPTED! +2 pts -> {points} pts] Score: {best_rb.total:.1f}/100")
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
                if worst_rb and worst_reply and (best_rb.total - worst_rb.total) >= 15.0:
                    with out_dpo.open("a", encoding="utf-8") as f:
                        f.write(json.dumps({
                            "prompt": brief, "chosen": tagged, "rejected": worst_reply,
                            "chosen_reward": best_rb.total, "rejected_reward": worst_rb.total, "mode": mode,
                        }, ensure_ascii=False) + "\n")
                    total_dpo += 1
            else:
                points -= 3
                score_val = best_rb.total if best_rb else 0.0
                print(f"  [FAILED! -3 pts -> {points} pts] Recording Last Will for Gen {gen + 1}...")
                will = record_last_will(
                    args.endpoint, data_dir, slug, mode, score_val,
                    best_rb.veto_errors if best_rb else ["Empty or timed-out output"],
                    best_rb.feedback if best_rb else [],
                )
                print(f"  [LAST WILL]: {will[:220]}")

            history.append({
                "ts": datetime.now(timezone.utc).isoformat(),
                "gen": gen, "slug": slug, "mode": mode,
                "best_reward": best_rb.total if best_rb else 0.0,
                "passed": passed, "survival_points_after": points,
            })
            hist_path.write_text(json.dumps(history[-250:], indent=2), encoding="utf-8")
            report_path.write_text(json.dumps({
                "started_at": started_at,
                "updated_at": datetime.now().isoformat(),
                "generations_run": gen,
                "briefs_tested": total_briefs,
                "gems_accepted": total_gems,
                "dpo_pairs": total_dpo,
                "best_score_seen": best_score_seen,
            }, indent=2), encoding="utf-8")

    print(f"\n[OVERNIGHT RSI COMPLETE at {datetime.now().strftime('%H:%M:%S')}] Gens={gen} | Briefs={total_briefs} | Gems={total_gems} | DPO={total_dpo} | Best={best_score_seen:.1f}/100")


if __name__ == "__main__":
    main()
