#!/usr/bin/env python3
"""ABSURDLY HARD Multi-Axis Reward Model (0-100) for AURA v5.

Only genuine end-to-end gems clear >= 90/100:
  1. End-to-End Structure (<header>, <nav>, >=4 <section>, <footer>, @media)  (0-20)
  2. Color Craft & Figma-Grade Contrast                                       (0-20)
  3. Typography & Editorial Scale                                             (0-15)
  4. Real Motion & 3D Craft (no free points for static pages!)                (0-25)
  5. Originality / Anti-Cheat Novelty (48% ceiling)                           (0-20)
  + Hard Veto -> 0.0 on any cheat (CodePen links, meta-leakage, missing footer, TorusKnot).
"""

import json
import re
from dataclasses import dataclass
from pathlib import Path

from validate_dataset import (
    MAX_JACCARD,
    extract_html,
    jaccard,
    token_ngrams,
    validate_html_candidate,
)

HEX_RE = re.compile(r"#(?:[0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b")


@dataclass
class RewardBreakdown:
    total: float
    structure: float
    color_craft: float
    typography: float
    motion_3d: float
    novelty: float
    max_similarity: float
    veto_errors: list[str]
    feedback: list[str]

    def summary(self) -> str:
        return (
            f"{self.total:5.1f}/100 "
            f"[Struct {self.structure:.0f}/20 | Color {self.color_craft:.0f}/20 | "
            f"Type {self.typography:.0f}/15 | Motion3D {self.motion_3d:.0f}/25 | "
            f"Novelty {self.novelty:.0f}/20 | MaxSim {self.max_similarity:.1%}]"
        )


def score_candidate(
    html: str,
    mode: str,
    existing_ngrams: list[set] | None = None,
    full_reply: str = "",
) -> RewardBreakdown:
    veto_errors = validate_html_candidate(html, mode, full_reply=full_reply)
    feedback: list[str] = []

    if not html:
        return RewardBreakdown(0, 0, 0, 0, 0, 0, 1.0, veto_errors, ["Return a complete <!DOCTYPE html>...</html> document."])

    # 1. End-to-End Structure (0-20) — brutal requirements
    structure = 0.0
    sections = len(re.findall(r"<section\b", html, re.I))
    if re.search(r"<header\b", html, re.I) and re.search(r"<nav\b", html, re.I):
        structure += 4.0
    else:
        feedback.append("Include both <header> and <nav> with real anchor links.")
    if sections >= 4:
        structure += 6.0
    else:
        feedback.append("Include at least 4 distinct semantic <section> blocks.")
    if re.search(r"<footer\b", html, re.I):
        structure += 5.0
    else:
        feedback.append("Include a full semantic <footer> at the bottom of the page.")
    if re.search(r"@media\s*\(", html, re.I):
        structure += 5.0
    else:
        feedback.append("Add responsive @media breakpoints for mobile/tablet.")

    # 2. Color Craft & Figma-Grade Depth (0-20)
    color_craft = 0.0
    css_vars = re.findall(r"--[a-zA-Z0-9_-]+\s*:", html)
    hexes = set(h.lower() for h in HEX_RE.findall(html))
    if len(css_vars) >= 6:
        color_craft += 7.0
    else:
        feedback.append("Define >= 6 semantic CSS variables in :root (bg, surface, ink, muted, accent, accent-2).")
    if 5 <= len(hexes) <= 12:
        color_craft += 7.0
    else:
        feedback.append("Use a cohesive 5-10 hex color palette (inspired by Figma editorial systems).")
    if any(k in html for k in ("backdrop-filter", "linear-gradient", "radial-gradient", "color-mix(", "box-shadow")):
        color_craft += 6.0
    else:
        feedback.append("Add real surface depth (box-shadow, backdrop-filter, or subtle gradients).")

    # 3. Typography & Editorial Scale (0-15)
    typography = 0.0
    if "fonts.googleapis.com" in html:
        typography += 5.0
    if "clamp(" in html:
        typography += 5.0
    if "letter-spacing" in html and "line-height" in html:
        typography += 5.0
    else:
        feedback.append("Set explicit display letter-spacing and tight line-height.")

    # 4. Real Motion & 3D Craft (0-25) — NO free points for static pages!
    motion_3d = 0.0
    gsap_calls = len(re.findall(r"\bgsap\.(?:to|from|fromTo|timeline)\(", html))
    hover_count = len(re.findall(r":hover\b", html))
    has_transition = "transition:" in html.replace(" ", "")
    if mode == "PROFESSIONAL":
        if 2 <= gsap_calls <= 3:
            motion_3d += 9.0
        else:
            feedback.append("Use 2-3 purposeful GSAP reveals (hero + cards + CTA) — never 0 or 1 static fade.")
        if hover_count >= 2 and has_transition:
            motion_3d += 8.0
        else:
            feedback.append("Add >= 2 tactile CSS :hover states with smooth transition: properties (links, buttons, cards).")
        if "grid-template-columns" in html and "transform" in html:
            motion_3d += 8.0
        else:
            feedback.append("Combine responsive CSS Grid with subtle hover transform elevation.")
    else:
        if "ShaderMaterial" in html or "THREE.Points" in html or "BufferGeometry" in html:
            motion_3d += 9.0
        elif "position:sticky" in html.replace(" ", "") or "pin:true" in html.replace(" ", ""):
            motion_3d += 8.0
        else:
            feedback.append("CRAZY mode needs custom GLSL ShaderMaterial, GPU THREE.Points wave field, or pinned/sticky scroll-over.")
        if "new Lenis" in html:
            motion_3d += 6.0
        if "ScrollTrigger" in html and "scrub" in html:
            motion_3d += 6.0
        else:
            feedback.append("Use scrubbed GSAP ScrollTrigger timelines for continuous scroll choreography.")
        if "pointermove" in html or "resize" in html:
            motion_3d += 4.0
        else:
            feedback.append("Add interactive pointermove or responsive resize handling.")

    # 5. Originality / Anti-Cheat Novelty (0-20)
    max_sim = 0.0
    if existing_ngrams:
        cand_ng = token_ngrams(html, n=5)
        if cand_ng:
            max_sim = max((jaccard(cand_ng, ex) for ex in existing_ngrams), default=0.0)
    if max_sim >= MAX_JACCARD:
        veto_errors.append(f"Too similar to existing dataset ({max_sim:.1%} >= {MAX_JACCARD:.0%})")
        novelty = 0.0
    else:
        novelty = round(20.0 * max(0.0, 1.0 - (max_sim / MAX_JACCARD)), 1)
        if max_sim >= 0.22:
            feedback.append(
                f"Low novelty (MaxSim {max_sim:.1%}, Novelty {novelty:.1f}/20). "
                "Redesign with fresh CSS class/variable names, a distinct asymmetric layout rhythm, original brand copy, and custom GLSL/GSAP choreography to push MaxSim below 20%."
            )

    # Anti-slop craft penalty for invented AI stats
    html_low = html.lower()
    if any(stat in html_low for stat in ("99.99%", "140+ enterprise teams", "4.8x faster")):
        novelty = max(0.0, round(novelty - 12.0, 1))
        feedback.append("Delete made-up AI stats (e.g. '99.99%', '4.8x faster', '140+ enterprise teams'); use real pricing or a specific named review instead.")

    raw_total = round(structure + color_craft + typography + motion_3d + novelty, 1)
    total = 0.0 if veto_errors else min(100.0, raw_total)

    return RewardBreakdown(
        total=total,
        structure=structure,
        color_craft=color_craft,
        typography=typography,
        motion_3d=motion_3d,
        novelty=novelty,
        max_similarity=max_sim,
        veto_errors=veto_errors,
        feedback=feedback,
    )


def main() -> None:
    data_dir = Path(__file__).resolve().parent / "data"
    train_path = data_dir / "train.jsonl"
    if not train_path.exists():
        print("No data/train.jsonl found.")
        return

    lines = train_path.read_text(encoding="utf-8").splitlines()
    htmls, modes, domains, replies = [], [], [], []
    for line in lines:
        obj = json.loads(line)
        asst = obj["messages"][2]["content"]
        m = re.search(r"domain=(\S+)\s+mode=(PROFESSIONAL|CRAZY)", asst)
        domains.append(m.group(1) if m else "unknown")
        modes.append(m.group(2) if m else "CRAZY")
        htmls.append(extract_html(asst))
        replies.append(asst)

    ngrams_all = [token_ngrams(h, n=5) for h in htmls]
    scores = []
    for i, (dom, mode, html, rep) in enumerate(zip(domains, modes, htmls, replies)):
        others = ngrams_all[:i] + ngrams_all[i + 1 :]
        rb = score_candidate(html, mode, others, full_reply=rep)
        scores.append(rb.total)
        if i < 6 or rb.total < 75:
            print(f"  {dom:26s} [{mode:12s}] -> {rb.summary()}")

    avg = sum(scores) / max(len(scores), 1)
    print(f"\n[BRUTAL REWARD BENCHMARK] {len(scores)} samples | avg={avg:.1f}/100 | min={min(scores):.1f} | max={max(scores):.1f}")


if __name__ == "__main__":
    main()
