## Forex LLM training pack
from transformers import AutoModelForCausalLM, Trainer, TrainingArguments
from peft import LoraConfig, get_peft_model
model = AutoModelForCausalLM.from_pretrained("Qwen/Qwen2.5-Coder-3B")
config = LoraConfig(r=16, lora_alpha=32, target_modules=["q_proj","v_proj"])
model = get_peft_model(model, config)
args = TrainingArguments(output_dir="out", per_device_train_batch_size=1, num_train_epochs=1)
Trainer(model=model, args=args, train_dataset=None).train()
model.save_pretrained("lora-forex")
