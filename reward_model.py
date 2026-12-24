#!/usr/bin/env python3
"""Multi-Axis Quantitative Reward System (0-100) for AURA Recursive Self-Learning.

Scores any generated HTML5 website across 5 objective axes + hard QA vetoes:
  1. Structure & Scroll Depth      (0-20 pts)
  2. Color Craft & Anti-Slop       (0-20 pts)
  3. Typography & Hierarchy        (0-15 pts)
  4. Mode-Specific Motion / 3D     (0-25 pts)
  5. Originality / Novelty         (0-20 pts)

Can be imported by `self_learn.py` OR run directly as a CLI benchmark on `data/train.jsonl`:
  python3 reward_model.py
"""

import json
import re
from dataclasses import asdict, dataclass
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
) -> RewardBreakdown:
    """Computes a deterministic 0-100 reward + actionable critique feedback."""
    veto_errors = validate_html_candidate(html, mode)
    feedback: list[str] = []

    if not html:
        return RewardBreakdown(0, 0, 0, 0, 0, 0, 1.0, veto_errors, ["Return a complete <!DOCTYPE html>...</html> document."])

    # 1. Structure & Scroll Depth (0-20)
    structure = 0.0
    sections = len(re.findall(r"<section\b", html, re.I))
    if sections >= 3:
        structure += 8.0
    if sections >= 4:
        structure += 3.0
    else:
        feedback.append("Add a 4th semantic <section> (e.g. proof/metrics or CTA finale) for richer scroll depth.")
    if re.search(r"<header\b", html, re.I):
        structure += 3.0
    else:
        feedback.append("Include a semantic <header> navigation bar.")
    if re.search(r"@media\s*\(", html, re.I):
        structure += 4.0
    else:
        feedback.append("Add responsive @media breakpoints for mobile viewports.")
    if "min-height" in html:
        structure += 2.0

    # 2. Color Craft & Anti-Slop (0-20)
    color_craft = 0.0
    css_vars = re.findall(r"--[a-zA-Z0-9_-]+\s*:", html)
    hexes = set(h.lower() for h in HEX_RE.findall(html))
    if len(css_vars) >= 5:
        color_craft += 8.0
    else:
        feedback.append("Define at least 5 semantic CSS custom properties inside :root (--bg, --surface, --ink, --accent, etc.).")
    if 4 <= len(hexes) <= 12:
        color_craft += 8.0
    elif len(hexes) >= 2:
        color_craft += 4.0
        feedback.append("Use a richer, cohesive 4-8 hex color palette.")
    if "backdrop-filter" in html or "linear-gradient" in html or "color-mix(" in html:
        color_craft += 4.0

    # 3. Typography & Hierarchy (0-15)
    typography = 0.0
    if "fonts.googleapis.com" in html:
        typography += 6.0
    else:
        feedback.append("Load curated Google Fonts (display + body + mono pairing).")
    if "clamp(" in html:
        typography += 5.0
    else:
        feedback.append("Use fluid clamp() sizing on hero/section display headings.")
    if "letter-spacing" in html and "line-height" in html:
        typography += 4.0

    # 4. Mode-Specific Motion & 3D Craft (0-25)
    motion_3d = 0.0
    gsap_calls = len(re.findall(r"\bgsap\.(?:to|from|fromTo|timeline)\(", html))
    uses_three = "from 'three'" in html or 'from "three"' in html
    if mode == "PROFESSIONAL":
        if 1 <= gsap_calls <= 3:
            motion_3d += 12.0
        else:
            feedback.append("Use 1-3 subtle GSAP entrances in PROFESSIONAL mode (no over-animation).")
        if "grid-template-columns" in html:
            motion_3d += 8.0
        else:
            feedback.append("Use structured CSS Grid (bento, split, or editorial rail) for product-grade layout.")
        if "ScrollTrigger" not in html and not uses_three:
            motion_3d += 5.0
    else:
        # CRAZY mode rewards real shaders, particle fields, Lenis, ScrollTrigger, or sticky curtains
        if "ShaderMaterial" in html or "THREE.Points" in html or "BufferGeometry" in html:
            motion_3d += 11.0
        elif "position:sticky" in html.replace(" ", "") or "pin:true" in html.replace(" ", ""):
            motion_3d += 10.0
        else:
            feedback.append("Elevate CRAZY mode with a custom GLSL ShaderMaterial, GPU THREE.Points particle field, or pinned/sticky scroll-over choreography.")
        if "new Lenis" in html:
            motion_3d += 6.0
        else:
            feedback.append("Sync Lenis smooth scroll with gsap.ticker for silky 60fps scroll inertia.")
        if "ScrollTrigger" in html:
            motion_3d += 5.0
        if "pointermove" in html or "resize" in html:
            motion_3d += 3.0

    # 5. Originality / Novelty (0-20)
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

    raw_total = round(structure + color_craft + typography + motion_3d + novelty, 1)
    # Hard veto zeroes out reward if fatal QA errors exist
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
    htmls, modes, domains = [], [], []
    for line in lines:
        obj = json.loads(line)
        asst = obj["messages"][2]["content"]
        m = re.search(r"domain=(\S+)\s+mode=(PROFESSIONAL|CRAZY)", asst)
        domains.append(m.group(1) if m else "unknown")
        modes.append(m.group(2) if m else "CRAZY")
        htmls.append(extract_html(asst))

    ngrams_all = [token_ngrams(h, n=5) for h in htmls]
    scores = []
    for i, (dom, mode, html) in enumerate(zip(domains, modes, htmls)):
        others = ngrams_all[:i] + ngrams_all[i + 1 :]
        rb = score_candidate(html, mode, others)
        scores.append(rb.total)
        if i < 6 or rb.total < 75:
            print(f"  {dom:26s} [{mode:12s}] -> {rb.summary()}")

    avg = sum(scores) / max(len(scores), 1)
    print(f"\n[REWARD BENCHMARK] {len(scores)} training samples | avg={avg:.1f}/100 | min={min(scores):.1f} | max={max(scores):.1f}")


if __name__ == "__main__":
    main()
