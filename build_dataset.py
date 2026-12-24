#!/usr/bin/env python3
"""Builds the curated JSONL fine-tuning dataset (train.jsonl & val.jsonl)
for AURA-3D: a specialized 3D storytelling, Three.js, GSAP, and art-directed color design model.

Also generates a local HTML preview gallery so you can visually inspect the
training templates in your browser before uploading to Colab/Kaggle.
"""

import json
import random
from pathlib import Path

from palettes import SYSTEM_PROMPT
from templates_3d_storytelling import STORYTELLING_SPECS, build_orbital_storytelling
from templates_awwwards_3d import build_awwwards_3d_templates
from templates_awwwards_editorial import build_awwwards_editorial_templates
from templates_shaders_and_motion import (
    HORIZONTAL_SPECS,
    SHADER_SPECS,
    build_glsl_shader_hero,
    build_pinned_horizontal_editorial,
)
from templates_systems_and_components import (
    CONFIGURATOR_SPECS,
    DESIGN_SYSTEM_SPECS,
    build_3d_configurator,
    build_design_system_showcase,
)

# Diverse realistic user prompt phrasings so the fine-tuned model generalizes
# across short prompts, detailed creative briefs, and redesign requests.
PROMPT_WRAPPERS = [
    "{base}",
    "I need a standout, non-generic web template. {base} Make sure the animations feel fluid and the colors are rich.",
    "Act strictly as a 3D & motion web designer—no chatbot fluff. {base}",
]


def to_chat_record(prompt: str, response: str, meta: dict) -> dict:
    return {
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
            {"role": "assistant", "content": response},
        ],
        "meta": meta,
    }


def main() -> None:
    root = Path(__file__).resolve().parent
    data_dir = root / "data"
    preview_dir = root / "preview_gallery"
    data_dir.mkdir(exist_ok=True)
    preview_dir.mkdir(exist_ok=True)

    base_examples = []

    for spec in STORYTELLING_SPECS:
        base_examples.append(build_orbital_storytelling(spec))

    for spec in SHADER_SPECS:
        base_examples.append(build_glsl_shader_hero(spec))

    for spec in HORIZONTAL_SPECS:
        base_examples.append(build_pinned_horizontal_editorial(spec))

    for spec in CONFIGURATOR_SPECS:
        base_examples.append(build_3d_configurator(spec))

    for palette_key, domain, prompt in DESIGN_SYSTEM_SPECS:
        base_examples.append(build_design_system_showcase(palette_key, domain, prompt))

    base_examples.extend(build_awwwards_3d_templates())
    base_examples.extend(build_awwwards_editorial_templates())

    # Build multi-phrasing training records while keeping validation strictly
    # on held-out examples so val loss measures real generalization.
    rng = random.Random(42)
    rng.shuffle(base_examples)

    val_count = max(4, len(base_examples) // 6)
    val_base = base_examples[:val_count]
    train_base = base_examples[val_count:]

    train_records = []
    for ex in train_base:
        for w_idx, wrapper in enumerate(PROMPT_WRAPPERS):
            train_records.append(
                to_chat_record(
                    prompt=wrapper.format(base=ex["prompt"]),
                    response=ex["response"],
                    meta={
                        "id": f"{ex['id']}_v{w_idx}",
                        "category": ex["category"],
                        "palette": ex["palette"],
                    },
                )
            )

    val_records = [
        to_chat_record(
            prompt=ex["prompt"],
            response=ex["response"],
            meta={"id": ex["id"], "category": ex["category"], "palette": ex["palette"]},
        )
        for ex in val_base
    ]

    rng.shuffle(train_records)

    train_path = data_dir / "train.jsonl"
    val_path = data_dir / "val.jsonl"

    with train_path.open("w", encoding="utf-8") as f:
        for rec in train_records:
            f.write(json.dumps({"messages": rec["messages"]}, ensure_ascii=False) + "\n")

    with val_path.open("w", encoding="utf-8") as f:
        for rec in val_records:
            f.write(json.dumps({"messages": rec["messages"]}, ensure_ascii=False) + "\n")

    # Export preview HTML files + an index gallery
    gallery_links = []
    for ex in sorted(base_examples, key=lambda x: (x["category"], x["id"])):
        html_start = ex["response"].find("```html\n")
        if html_start != -1:
            html_code = ex["response"][html_start + len("```html\n") :]
            html_end = html_code.rfind("\n```")
            if html_end != -1:
                html_code = html_code[:html_end]
            out_file = preview_dir / f"{ex['id']}.html"
            out_file.write_text(html_code, encoding="utf-8")
            gallery_links.append(
                f'<li><a href="{out_file.name}" target="_blank"><strong>{ex["id"]}</strong> '
                f'<span>[{ex["category"]} · {ex["palette"]}]</span></a></li>'
            )

    index_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <title>AURA-3D Training Dataset Preview Gallery</title>
  <style>
    body {{ background:#0B090A; color:#F4EDE4; font-family:system-ui,sans-serif; padding:3rem; max-width:920px; margin:0 auto; }}
    h1 {{ font-size:2.2rem; margin-bottom:0.5rem; }}
    p {{ color:#A3958B; margin-bottom:2rem; }}
    ul {{ list-style:none; padding:0; display:grid; gap:0.75rem; }}
    a {{ display:flex; justify-content:space-between; padding:1rem 1.25rem; border-radius:12px; background:#161214; border:1px solid rgba(242,184,128,0.18); color:#F4EDE4; text-decoration:none; }}
    a:hover {{ border-color:#D96B27; }}
    span {{ color:#F2B880; font-family:monospace; font-size:0.85rem; }}
  </style>
</head>
<body>
  <h1>AURA-3D Dataset Preview Gallery</h1>
  <p>{len(base_examples)} distinct handcrafted templates ({len(train_records)} training samples, {len(val_records)} held-out validation samples). Click any template to preview its live Three.js + GSAP output.</p>
  <ul>
    {"".join(gallery_links)}
  </ul>
</body>
</html>"""
    (preview_dir / "index.html").write_text(index_html, encoding="utf-8")

    print(f"Built {len(base_examples)} unique templates.")
    print(f"  -> {train_path} ({len(train_records)} samples)")
    print(f"  -> {val_path} ({len(val_records)} samples)")
    print(f"  -> {preview_dir / 'index.html'} (visual preview gallery)")


if __name__ == "__main__":
    main()
