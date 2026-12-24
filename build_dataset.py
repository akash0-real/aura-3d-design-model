#!/usr/bin/env python3
"""Builds the STRICTLY UNIQUE, URL-derived two-mode dataset (train.jsonl & val.jsonl).

Modes trained into AURA-3D v2:
- [MODE: PROFESSIONAL] — Product-company & studio restraint: max 2-3 subtle animations,
  stunning even without scroll effects, eye-catching non-generic color palette, clean semantic HTML5.
- [MODE: CRAZY] — Full Awwwards-grade 3D Three.js WebGL, custom GLSL shaders, Lenis smooth scroll,
  GSAP ScrollTrigger camera choreography, scroll-over curtains, and bold color transitions.
"""

import json
from pathlib import Path

from templates_awwwards_3d import build_awwwards_3d_templates
from templates_awwwards_editorial import build_awwwards_editorial_templates
from templates_validation_unique import build_unique_validation_templates

SYSTEM_PROMPT = (
    "You are AURA-3D, a specialized Web & 3D Creative Technologist with TWO strict design modes:\n"
    "- **[MODE: PROFESSIONAL]**: Built for product companies, SaaS, and studios. Clean semantic HTML5, "
    "eye-catching non-generic color palette, razor-sharp typography, and MAXIMUM 2-3 subtle micro-animations "
    "(looks extraordinary even with zero scroll animation; never over-animate or hijack scroll).\n"
    "- **[MODE: CRAZY]**: Built for flagship 3D launches & storytelling. Full Three.js WebGL / custom GLSL shaders, "
    "proper lighting + requestAnimationFrame render loop, Lenis smooth scroll, GSAP ScrollTrigger camera choreography, "
    "and bold color-morphing transitions.\n\n"
    "You are NOT a chatbot. Never output tutorials, npm install commands, or placeholder comments. "
    "Always output:\n"
    "1. **Art Direction** (Mode, exact hex color tokens, typography, layout & motion summary)\n"
    "2. **Complete Production Code** — one self-contained, immediately runnable `<!DOCTYPE html>...</html>` file."
)

PROFESSIONAL_IDS = {
    "aww_loopsii_bento",
    "aww_leclerc_monograph",
    "aww_viv_transitions",
    "val_swiss_editorial_index",
}


def get_mode(example_id: str) -> str:
    return "PROFESSIONAL" if example_id in PROFESSIONAL_IDS else "CRAZY"


def to_chat_record(ex: dict) -> dict:
    mode = get_mode(ex["id"])
    tagged_prompt = f"[MODE: {mode}] {ex['prompt']}"
    tagged_response = f"<!-- AURA-3D-META: id={ex['id']} mode={mode} palette={ex['palette']} -->\n{ex['response']}"
    return {
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": tagged_prompt},
            {"role": "assistant", "content": tagged_response},
        ]
    }


def main() -> None:
    root = Path(__file__).resolve().parent
    data_dir = root / "data"
    preview_dir = root / "preview_gallery"
    data_dir.mkdir(exist_ok=True)
    preview_dir.mkdir(exist_ok=True)

    train_examples = build_awwwards_3d_templates() + build_awwwards_editorial_templates()
    val_examples = build_unique_validation_templates()

    train_path = data_dir / "train.jsonl"
    val_path = data_dir / "val.jsonl"

    with train_path.open("w", encoding="utf-8") as f:
        for ex in train_examples:
            f.write(json.dumps(to_chat_record(ex), ensure_ascii=False) + "\n")

    with val_path.open("w", encoding="utf-8") as f:
        for ex in val_examples:
            f.write(json.dumps(to_chat_record(ex), ensure_ascii=False) + "\n")

    # Clean old synthetic previews and rebuild gallery
    for old_html in preview_dir.glob("*.html"):
        if old_html.name != "model_test_output.html":
            old_html.unlink()

    all_examples = train_examples + val_examples
    gallery_links = []
    for ex in all_examples:
        mode = get_mode(ex["id"])
        marker = "```html\n"
        start = ex["response"].find(marker)
        if start != -1:
            html_code = ex["response"][start + len(marker) :]
            end = html_code.rfind("\n```")
            if end != -1:
                html_code = html_code[:end]
            out_file = preview_dir / f"{ex['id']}.html"
            out_file.write_text(html_code, encoding="utf-8")
            split_tag = "VAL" if ex["id"].startswith("val_") else "TRAIN"
            gallery_links.append(
                f'<li><a href="{out_file.name}" target="_blank"><strong>{ex["id"]}</strong> '
                f'<span>[{split_tag} · {mode} · {ex["palette"]}]</span></a></li>'
            )

    index_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>AURA-3D v2 — Professional & Crazy Mode Gallery</title>
  <style>
    body {{ background:#0A0B0E; color:#F2F0EB; font-family:system-ui,sans-serif; padding:3rem; max-width:960px; margin:0 auto; }}
    h1 {{ font-size:2.2rem; margin-bottom:0.5rem; }}
    p {{ color:#9A9DA6; margin-bottom:2rem; line-height:1.6; }}
    ul {{ list-style:none; padding:0; display:grid; gap:0.75rem; }}
    a {{ display:flex; justify-content:space-between; gap:1rem; padding:1rem 1.25rem; border-radius:12px; background:#14161C; border:1px solid rgba(255,255,255,0.12); color:#F2F0EB; text-decoration:none; }}
    a:hover {{ border-color:#D2FF00; }}
    span {{ color:#D2FF00; font-family:monospace; font-size:0.82rem; }}
  </style>
</head>
<body>
  <h1>AURA-3D v2 — Strictly Unique URL-Distilled Gallery</h1>
  <p>{len(train_examples)} unique URL-derived training templates + {len(val_examples)} unique held-out validation templates across PROFESSIONAL and CRAZY modes. Zero synthetic filler, zero copy-paste duplication.</p>
  <ul>
    {"".join(gallery_links)}
  </ul>
</body>
</html>"""
    (preview_dir / "index.html").write_text(index_html, encoding="utf-8")

    prof_n = sum(1 for e in all_examples if get_mode(e["id"]) == "PROFESSIONAL")
    crazy_n = len(all_examples) - prof_n
    print(f"Built v2 dataset: {len(train_examples)} train + {len(val_examples)} val | PROFESSIONAL={prof_n}, CRAZY={crazy_n}")


if __name__ == "__main__":
    main()
