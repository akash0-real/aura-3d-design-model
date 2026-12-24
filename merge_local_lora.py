#!/usr/bin/env python3
"""Merges a locally trained PEFT LoRA adapter into its base Hugging Face model
(in FP16 on CPU so it fits cleanly without GPU VRAM pressure) for GGUF export.
"""

import argparse
from pathlib import Path

import torch
from peft import PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", default="deepseek-ai/deepseek-coder-1.3b-instruct")
    parser.add_argument("--lora", default="local_deepseek_lora")
    parser.add_argument("--out", default="merged_deepseek_1.3b")
    args = parser.parse_args()

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    print(f"[1/3] Loading base model in FP16 on CPU: {args.base}")
    base_model = AutoModelForCausalLM.from_pretrained(
        args.base,
        torch_dtype=torch.float16,
        device_map="cpu",
        trust_remote_code=True,
    )
    tokenizer = AutoTokenizer.from_pretrained(args.lora, trust_remote_code=True)

    print(f"[2/3] Merging LoRA adapter: {args.lora}")
    model = PeftModel.from_pretrained(base_model, args.lora)
    merged = model.merge_and_unload()

    print(f"[3/3] Saving merged FP16 model -> {out_dir}/")
    merged.save_pretrained(out_dir, safe_serialization=True)
    tokenizer.save_pretrained(out_dir)
    print("[DONE] Merge complete.")


if __name__ == "__main__":
    main()
