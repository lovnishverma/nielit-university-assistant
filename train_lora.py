"""LoRA Fine-Tuning Script for Qwen2.5-0.5B-Instruct on dataset.jsonl.

Run this script if you want to permanently adapt the model weights on the
5,159 NIELIT Deemed University instruction pairs.
Requirements:
    pip install peft datasets
Usage:
    python train_lora.py
"""
import os
import torch
from datasets import load_dataset
from transformers import (
    AutoModelForCausalLM,
    AutoTokenizer,
    TrainingArguments,
    Trainer,
    DataCollatorForSeq2Seq
)

MODEL_ID = "Qwen/Qwen2.5-0.5B-Instruct"
DATASET_PATH = "dataset.jsonl"
OUTPUT_DIR = "./lora_adapter"

def main():
    try:
        from peft import LoraConfig, get_peft_model, TaskType
    except ImportError:
        print("\n[ERROR] 'peft' is not installed. Please run: pip install peft\n")
        return

    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"Compute device for training: {device}")
    if device != "cuda":
        print("[WARNING] CUDA GPU not detected. Training on CPU will be slow.")

    print(f"Loading base model: {MODEL_ID}...")
    dtype = torch.float16 if device == "cuda" else torch.float32

    tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token

    model = AutoModelForCausalLM.from_pretrained(
        MODEL_ID,
        torch_dtype=dtype,
        device_map=device
    )

    lora_config = LoraConfig(
        task_type=TaskType.CAUSAL_LM,
        r=8,
        lora_alpha=16,
        lora_dropout=0.05,
        target_modules=["q_proj", "v_proj", "k_proj", "o_proj"]
    )
    model = get_peft_model(model, lora_config)
    model.print_trainable_parameters()

    print(f"Loading dataset from {DATASET_PATH}...")
    raw_dataset = load_dataset("json", data_files=DATASET_PATH, split="train")

    def format_prompt(sample):
        messages = [
            {
                "role": "system",
                "content": (
                    "You are the official AI Assistant for NIELIT Deemed to be University, Ropar. "
                    "Provide accurate information regarding admissions, courses, fees, faculty, and facilities."
                )
            },
            {"role": "user", "content": sample["instruction"]},
            {"role": "assistant", "content": sample["output"]}
        ]
        text = tokenizer.apply_chat_template(messages, tokenize=False)
        tokenized = tokenizer(text, max_length=512, truncation=True)
        tokenized["labels"] = tokenized["input_ids"].copy()
        return tokenized

    print("Tokenizing dataset...")
    tokenized_dataset = raw_dataset.map(format_prompt, remove_columns=raw_dataset.column_names)

    training_args = TrainingArguments(
        output_dir=OUTPUT_DIR,
        per_device_train_batch_size=4,
        gradient_accumulation_steps=2,
        num_train_epochs=3,
        learning_rate=2e-4,
        fp16=(device == "cuda"),
        logging_steps=25,
        save_strategy="epoch",
        optim="adamw_torch",
        report_to="none"
    )

    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=tokenized_dataset,
        data_collator=DataCollatorForSeq2Seq(tokenizer, pad_to_multiple_of=8)
    )

    print("\nStarting LoRA fine-tuning...")
    trainer.train()

    print(f"\nFine-tuning complete! Saving adapter weights to '{OUTPUT_DIR}'...")
    model.save_pretrained(OUTPUT_DIR)
    tokenizer.save_pretrained(OUTPUT_DIR)
    print("Ready to use in app.py!")

if __name__ == "__main__":
    main()
