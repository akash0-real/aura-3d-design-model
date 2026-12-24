# AURA-3D — Custom 3D Storytelling & GSAP Design Model Studio

A complete fine-tuning pipeline to create a specialized, compact **`.gguf`** design model (no chatbot fluff) focused on **Three.js 3D storytelling**, **custom GLSL shaders**, **GSAP + ScrollTrigger choreography**, **bespoke generative SVG art**, and **non-generic editorial color palettes**.

> **Note on "images" vs. code:** A language/code model (like Qwen) generates **runnable code** (Three.js 3D scenes, procedural GLSL shaders, interactive SVG illustrations, and GSAP animations) rather than raster PNG/JPG photos. Every template in this dataset uses real-time WebGL shaders, 3D geometry, or generative SVG so your designs look complete and rich without broken external images.

---

## Project Structure

- `palettes.py` — 12 curated editorial & cinematic color systems (light & dark modes, typography pairings, Three.js lighting hex codes, zero generic purple/indigo defaults).
- `templates_3d_storytelling.py` — Full-page Three.js + GSAP ScrollTrigger 3D storytelling scenes (horology tourbillon, architectural monoliths, bioluminescent abyss, solar sail, botanical glass).
- `templates_shaders_and_motion.py` — Custom Three.js GLSL fragment shader heroes (`liquid_silk`, `contour_plasma`) + GSAP pinned horizontal scroll exhibitions with bespoke SVG plates.
- `templates_systems_and_components.py` — Interactive Three.js PBR product configurators + art-directed color & GSAP motion design system showcases.
- `build_dataset.py` — Generates `data/train.jsonl`, `data/val.jsonl`, and `preview_gallery/index.html`.
- `validate_dataset.py` — Verifies schema, complete HTML structure, absence of placeholders/generic colors, and 6144-token budget fit.
- `train_and_export_gguf.ipynb` — Ready-to-run **Google Colab (free T4 GPU)** Unsloth QLoRA notebook that trains and exports a `Q4_K_M.gguf` file.

---

## Step 1: Preview the Training Templates Locally (Optional)

Before training, you can visually inspect every template in `preview_gallery/index.html` in your browser:

```bash
cd /home/akash/project/ai-design-i-have
python3 -m http.server 8765 -d preview_gallery
# Open http://localhost:8765 in your browser
```

---

## Step 2: Fine-Tune & Export `.gguf` on Google Colab (Free T4 GPU)

Your laptop has an RTX 3050 (6 GB VRAM), which is great for **running** the final GGUF in LM Studio, while Google Colab's free T4 (16 GB VRAM) handles the QLoRA training + GGUF export cleanly in ~10–15 minutes:

1. Open [Google Colab](https://colab.research.google.com/) and upload `train_and_export_gguf.ipynb`.
2. Go to **Runtime → Change runtime type → T4 GPU**.
3. Run Cell 1 (installs Unsloth) and Cell 2 (upload `data/train.jsonl` and `data/val.jsonl`).
4. In Cell 3, choose your model size:
   - **`unsloth/Qwen2.5-Coder-3B-Instruct-bnb-4bit`** *(Default)* — Compact ~2.1 GB `.gguf`, fewer parameters, blazing fast on your RTX 3050 6 GB.
   - **`unsloth/Qwen2.5-Coder-7B-Instruct-bnb-4bit`** — ~4.7 GB `.gguf`, deeper Three.js/GLSL/GSAP capability, still fits your RTX 3050 6 GB.
5. Run Cells 4–7. Cell 7 exports `aura3d_gguf/*-Q4_K_M.gguf`.
6. Download the `.gguf` (or run Cell 8 to copy it to your Google Drive for faster download).

---

## Step 3: Load Your Custom `.gguf` in LM Studio

1. Place the downloaded `.gguf` file into your LM Studio models folder (or import it).
2. In LM Studio, set the **System Prompt** to match the training prompt (so it stays in strict design-only mode with zero chatbot filler):

```text
You are AURA-3D, a specialized Creative Technologist and 3D Storytelling Web Designer. You are NOT a general chatbot. Never add small talk, disclaimers, or generic filler. For every design request, output:
1. **Art Direction** — Palette tokens (with hex values), typography pairing, lighting/3D mood, and GSAP motion choreography.
2. **Complete Production Code** — A single, self-contained, runnable HTML5 document using Three.js (ES modules) and GSAP + ScrollTrigger, with rich non-generic color systems, procedural 3D/shader/SVG visuals, responsive layout, and smooth 60fps animations. Never use placeholder comments or truncated code.
```

3. Recommended sampling settings for creative yet valid Three.js + GSAP code:
   - **Temperature:** `0.65`
   - **Top-P:** `0.9`
   - **Context Length:** `8192`

---

## Expanding the Dataset

To make the model even stronger, add new entries to `STORYTELLING_SPECS`, `SHADER_SPECS`, `HORIZONTAL_SPECS`, or `CONFIGURATOR_SPECS` (or add new palettes in `palettes.py`), then re-run:

```bash
python3 build_dataset.py && python3 validate_dataset.py
```
