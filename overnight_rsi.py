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
    "\n\nSTRICT GUARDRAILS (VIOLATION = INSTANT 0/100):\n"
    "- NEVER mention external agent skills, REA, MCP tools, CodePen/JSFiddle links, or meta-design phrases ('Inspired by https://...', 'palette tokens', 'semantic CSS variables', 'zero bento boxes', 'zero generic placeholders', 'high-contrast A11Y'). Write crisp, half-length authentic copy saying what the brand actually does.\n"
    "- DEFAULT ANTI-SLOP CRAFT: Delete tiny eyebrow labels above <h1>; lose italics; pick a brand-fitting font; make <h1> huge (`clamp`); use real bold colors (not bland beige); include one big focal visual; keep 3 concise links in <nav>; put the brand name on header & footer; use ONE clear CTA button saying what happens on click; NEVER invent fake AI stats ('99.99% uptime', '4.8x faster', '140+ teams'); break up matching cards with asymmetric layouts; show upfront pricing or a specific named review.\n"
    "- Output ONLY pure, standalone, immediately runnable HTML5 + CSS + JS with ZERO runtime JS errors.\n"
    "- Every single page MUST have <header>, <nav>, >= 4 unique semantic <section>s (never duplicate id=), and <footer>. NEVER put `position: fixed` on <main> or <footer>, and NEVER put `display: flex; align-items: center` on `body`.\n"
    "- Define >= 6 semantic CSS variables in :root (bg, surface, ink, muted, accent, accent-2) with high contrast (>= 4.5:1) and ALWAYS set `body { background: var(--*-bg); color: var(--*-ink); }`.\n"
    "- In PROFESSIONAL mode: include 2-3 GSAP `gsap.from(...)` reveals (NEVER `gsap.to(..., { opacity: 0 })`), explicit letter-spacing + line-height, AND >= 2 tactile CSS :hover states with transition: properties.\n"
    "- In CRAZY mode: ALWAYS load Three.js with `<script type=\"importmap\">{\"imports\":{\"three\":\"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js\"}}</script>` followed by `<script type=\"module\"> import * as THREE from 'three'; ...` (NEVER `<script src=\"...three.module.js\">`!). Include custom GLSL ShaderMaterial or GPU THREE.Points (NEVER TorusKnotGeometry!), `new Lenis()` with `lenis.on('scroll', ScrollTrigger.update)` (NEVER `lenis.init()` or `gsap.ticker.set()`), `ScrollTrigger.min.js` + `gsap.registerPlugin(ScrollTrigger)`, and pointermove/resize handlers.\n"
)


def should_stop(deadline_ts: float | None, stop_hour: int | None, stop_minute: int) -> bool:
    if deadline_ts is not None:
        return time.time() >= deadline_ts
    if stop_hour is None:
        return False
    now = datetime.now()
    return (now.hour > stop_hour) or (now.hour == stop_hour and now.minute >= stop_minute)


def main() -> None:
    parser = argparse.ArgumentParser(description="Continuous Evolutionary Last-Will RSI Runner (3D + Professional)")
    parser.add_argument("--endpoint", default="http://localhost:1234/v1/chat/completions")
    parser.add_argument("--model", default="aura-v5-7b")
    parser.add_argument("--mode", choices=["both", "crazy", "professional"], default="both")
    parser.add_argument("--min-reward", type=float, default=90.0)
    parser.add_argument("--max-shots", type=int, default=2)
    parser.add_argument("--start-points", type=int, default=2)
    parser.add_argument("--stop-hour", type=int, default=9)
    parser.add_argument("--stop-minute", type=int, default=0)
    parser.add_argument("--hours", type=float, default=None, help="Run for N hours from now (overrides --stop-hour/--stop-minute)")
    parser.add_argument("--max-generations", type=int, default=None, help="Optional cap on generations to run")
    parser.add_argument("--target-gems", type=int, default=None, help="Stop cleanly once N new >=min-reward gems are accepted")
    args = parser.parse_args()

    data_dir = Path(__file__).resolve().parent / "data"
    out_sft = data_dir / "self_learned.jsonl"
    out_dpo = data_dir / "dpo_pairs.jsonl"
    hist_path = data_dir / "reward_history.json"
    report_path = data_dir / "overnight_report.json"

    existing_ngrams = load_existing_ngrams(data_dir)
    history = json.loads(hist_path.read_text(encoding="utf-8")) if hist_path.exists() else []

    deadline_ts = (time.time() + args.hours * 3600.0) if args.hours is not None else None
    effective_stop_hour = None if (args.target_gems is not None and args.hours is None) else args.stop_hour
    only_mode = None if args.mode == "both" else args.mode.upper()

    gen = 0
    total_gems = 0
    pro_gems = 0
    crazy_gems = 0
    pro_tested = 0
    crazy_tested = 0
    total_dpo = 0
    total_briefs = 0
    best_score_seen = 0.0
    best_pro_score = 0.0
    best_crazy_score = 0.0
    started_at = datetime.now().isoformat()

    if args.target_gems is not None and args.hours is None:
        stop_desc = f"until {args.target_gems} new gems"
    elif args.hours is not None:
        stop_desc = f"for {args.hours:.1f}h" + (f" (or {args.target_gems} gems)" if args.target_gems else "")
    else:
        stop_desc = f"until {args.stop_hour:02d}:{args.stop_minute:02d} local"
    print(
        f"[CONTINUOUS RSI STARTED] {started_at} | Mode={args.mode.upper()} | Model={args.model} | "
        f"Run {stop_desc} | Bar>={args.min_reward:.0f}/100 | +2/-3 Survival | MaxShots={args.max_shots}",
        flush=True,
    )

    while not should_stop(deadline_ts, effective_stop_hour, args.stop_minute):
        if args.target_gems is not None and total_gems >= args.target_gems:
            print(f"[TARGET GEMS REACHED] {total_gems}/{args.target_gems} — stopping cleanly.", flush=True)
            break
        if args.max_generations is not None and gen >= args.max_generations:
            print(f"[MAX GENERATIONS REACHED] {gen}/{args.max_generations} — stopping cleanly.", flush=True)
            break
        gen += 1
        points = args.start_points
        lead_mode = "CRAZY" if gen % 2 == 1 else "PROFESSIONAL"
        briefs = generate_dynamic_briefs(data_dir, rounds=6, lead_mode=lead_mode, only_mode=only_mode)
        print(f"\n================ RSI GEN {gen} ({datetime.now().strftime('%H:%M:%S')}) [Lead: {only_mode or lead_mode}] ================", flush=True)

        for mode, slug, brief in briefs:
            if args.target_gems is not None and total_gems >= args.target_gems:
                print(f"[TARGET GEMS REACHED] {total_gems}/{args.target_gems} — stopping cleanly.", flush=True)
                break
            if should_stop(deadline_ts, effective_stop_hour, args.stop_minute):
                print(f"[STOP TIME REACHED] {datetime.now().strftime('%H:%M:%S')} — stopping cleanly.", flush=True)
                break
            if points <= 0:
                print(f"[GEN {gen} ELIMINATED] Points={points} <= 0 -> spawning Gen {gen + 1} with updated Last Wills...")
                break

            total_briefs += 1
            if mode == "CRAZY":
                crazy_tested += 1
            else:
                pro_tested += 1

            graveyard_ctx = load_graveyard_lessons(data_dir, limit=5, mode=mode)
            default_tip = (
                " Always include <header>, <nav>, >=4 <section>s, <footer>, custom Three.js GLSL ShaderMaterial or THREE.Points (never TorusKnot), Lenis, scrubbed ScrollTrigger, and pointermove/resize."
                if mode == "CRAZY"
                else " Always include <header>, <nav>, >=4 <section>s, <footer>, 2-3 GSAP reveals, and >=2 tactile :hover transitions."
            )
            user_brief = (
                f"{brief}\n\n"
                f"MANDATORY CHECKLIST FROM FALLEN {mode} PREDECESSORS (READ & OBEY):{graveyard_ctx or default_tip}"
            )
            print(f"\n--- Gen {gen} | {slug} [{mode}] | Points: {points} ---")
            messages = [
                {"role": "system", "content": SYSTEM_PROMPT + PURE_CODE_GUARD + graveyard_ctx},
                {"role": "user", "content": user_brief},
            ]

            best_reply, best_rb = None, None
            worst_reply, worst_rb = None, None
            passed = False

            shot_temp = 0.68
            for shot in range(1, args.max_shots + 1):
                try:
                    reply = call_lm_studio(
                        args.endpoint,
                        messages,
                        temperature=shot_temp,
                        max_tokens=4800,
                        model=args.model,
                    )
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
                if mode == "CRAZY":
                    best_crazy_score = max(best_crazy_score, rb.total)
                else:
                    best_pro_score = max(best_pro_score, rb.total)

                if rb.total >= args.min_reward and not rb.veto_errors:
                    passed = True
                    break

                critique = [f"- [VETO] {e}" for e in rb.veto_errors] + [f"- [BOOST] {f}" for f in rb.feedback]
                if not rb.veto_errors:
                    shot_temp = 0.84
                    mode_hint = (
                        "Keep it strictly PROFESSIONAL (NO Three.js/WebGL, 2-3 GSAP gsap.from() calls, tactile :hover + transition). "
                        "Boldly redesign the asymmetric layout rhythm, CSS class/variable names, visual composition, and authentic brand copy from scratch."
                        if mode == "PROFESSIONAL"
                        else "Keep EVERY 3D/CRAZY technical requirement intact (<script type=\"importmap\">, <script type=\"module\"> import * as THREE from 'three', WebGLRenderer + renderer.render + requestAnimationFrame, Lenis, ScrollTrigger.min.js + gsap.registerPlugin(ScrollTrigger), pointermove/resize). "
                        "Boldly redesign the layout rhythm, CSS class/variable names, GLSL shader math / THREE.Points geometry, and authentic brand copy from scratch."
                    )
                    retry_user = (
                        f"{user_brief}\n\n"
                        f"RETRY (previous attempt passed all technical gates at {rb.summary()} with 0 vetoes, but missed {args.min_reward:.0f}/100 due to template similarity). "
                        f"{mode_hint}\nFix EVERY item below and output ONLY Art Direction + complete runnable ```html ... ```:\n"
                        + "\n".join(critique)
                    )
                else:
                    shot_temp = 0.55
                    retry_user = (
                        f"{user_brief}\n\n"
                        f"RETRY (previous attempt FAILED at {rb.summary()} — need >= {args.min_reward:.0f}/100, 0 vetoes). "
                        "Start fresh, fix EVERY item below, and output ONLY Art Direction + complete runnable ```html ... ```:\n"
                        + "\n".join(critique)
                    )
                # Fresh single-turn retry prevents 7B models from copying Shot 1 verbatim and doubles Shot 2 speed
                messages = [
                    {"role": "system", "content": SYSTEM_PROMPT + PURE_CODE_GUARD + graveyard_ctx},
                    {"role": "user", "content": retry_user},
                ]

            if passed and best_rb and best_reply:
                points += 2
                total_gems += 1
                if mode == "CRAZY":
                    crazy_gems += 1
                else:
                    pro_gems += 1
                print(f"  [GEM #{total_gems} ({mode}) ACCEPTED! +2 pts -> {points} pts] Score: {best_rb.total:.1f}/100")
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
                "mode": args.mode,
                "model": args.model,
                "generations_run": gen,
                "briefs_tested": total_briefs,
                "pro_tested": pro_tested,
                "crazy_tested": crazy_tested,
                "gems_accepted": total_gems,
                "pro_gems": pro_gems,
                "crazy_gems": crazy_gems,
                "dpo_pairs": total_dpo,
                "best_score_seen": best_score_seen,
                "best_pro_score": best_pro_score,
                "best_crazy_score": best_crazy_score,
            }, indent=2), encoding="utf-8")

    print(
        f"\n[CONTINUOUS RSI COMPLETE at {datetime.now().strftime('%H:%M:%S')}] "
        f"Gens={gen} | Briefs={total_briefs} (PRO={pro_tested}, 3D/CRAZY={crazy_tested}) | "
        f"Gems={total_gems} (PRO={pro_gems}, 3D/CRAZY={crazy_gems}) | DPO={total_dpo} | "
        f"Best PRO={best_pro_score:.1f} | Best 3D/CRAZY={best_crazy_score:.1f}"
    )


if __name__ == "__main__":
    main()
