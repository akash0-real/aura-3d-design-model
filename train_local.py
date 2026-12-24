#!/usr/bin/env python3
"""Local RTX 3050 (6 GB VRAM) QLoRA Trainer for AURA-3D v2.

Designed to utilize your local GPU for fast incremental LoRA training on compact
1.5B / 3B Qwen coder models while saving Google Colab T4 for the full 7B GGUF export.

Before running locally on RTX 3050 6 GB:
1. Close LM Studio to free the ~4.1 GB VRAM.
2. Create a venv and install:
   pip install torch transformers datasets peft bitsandbytes trl accelerate
3. Run:
   python3 train_local.py --model Qwen/Qwen2.5-Coder-1.5B-Instruct --epochs 3
"""

import argparse
from pathlib import Path

import torch
from datasets import load_dataset
from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
from trl import SFTConfig, SFTTrainer


def main() -> None:
    parser = argparse.ArgumentParser(description="Local 6 GB VRAM QLoRA trainer for AURA-3D")
    parser.add_argument("--model", default="Qwen/Qwen2.5-Coder-1.5B-Instruct", help="HF base model (1.5B fits 6GB comfortably; 3B tight)")
    parser.add_argument("--epochs", type=int, default=3)
    parser.add_argument("--max-seq-len", type=int, default=2048)
    parser.add_argument("--lr", type=float, default=1.5e-4)
    parser.add_argument("--out", default="local_lora_adapter")
    args = parser.parse_args()

    if not torch.cuda.is_available():
        raise RuntimeError("CUDA GPU not detected. Local QLoRA requires your NVIDIA RTX 3050.")

    free_gb = torch.cuda.mem_get_info()[0] / (1024**3)
    print(f"[GPU] {torch.cuda.get_device_name(0)} | Free VRAM: {free_gb:.2f} GB")
    if free_gb < 4.5:
        print("[WARN] Free VRAM < 4.5 GB. Close LM Studio first so training doesn't OOM!")

    bnb_config = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_quant_type="nf4",
        bnb_4bit_use_double_quant=True,
        bnb_4bit_compute_dtype=torch.float16,
    )

    tokenizer = AutoTokenizer.from_pretrained(args.model, trust_remote_code=True)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    if not getattr(tokenizer, "chat_template", None):
        tokenizer.chat_template = (
            "{% for message in messages %}"
            "<|im_start|>{{ message['role'] }}\n{{ message['content'] }}<|im_end|>\n"
            "{% endfor %}"
        )

    model = AutoModelForCausalLM.from_pretrained(
        args.model,
        quantization_config=bnb_config,
        device_map="auto",
        trust_remote_code=True,
    )
    model = prepare_model_for_kbit_training(model, use_gradient_checkpointing=True)

    lora_cfg = LoraConfig(
        r=16,
        lora_alpha=16,
        target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
        lora_dropout=0.05,
        bias="none",
        task_type="CAUSAL_LM",
    )
    model = get_peft_model(model, lora_cfg)
    model.print_trainable_parameters()

    data_dir = Path(__file__).resolve().parent / "data"
    ds = load_dataset(
        "json",
        data_files={"train": str(data_dir / "train.jsonl"), "validation": str(data_dir / "val.jsonl")},
    )

    def fmt(batch):
        return {
            "text": [
                tokenizer.apply_chat_template(m, tokenize=False, add_generation_prompt=False)
                for m in batch["messages"]
            ]
        }

    ds = ds.map(fmt, batched=True)

    trainer = SFTTrainer(
        model=model,
        processing_class=tokenizer,
        train_dataset=ds["train"],
        eval_dataset=ds["validation"],
        args=SFTConfig(
            output_dir=args.out,
            dataset_text_field="text",
            max_length=args.max_seq_len,
            per_device_train_batch_size=1,
            gradient_accumulation_steps=8,
            num_train_epochs=args.epochs,
            learning_rate=args.lr,
            fp16=True,
            optim="paged_adamw_8bit",
            lr_scheduler_type="cosine",
            logging_steps=2,
            eval_strategy="epoch",
            save_strategy="epoch",
            report_to="none",
        ),
    )

    trainer.train()
    model.save_pretrained(args.out)
    tokenizer.save_pretrained(args.out)
    print(f"[DONE] Saved local LoRA adapter -> {args.out}/")


if __name__ == "__main__":
    main()
