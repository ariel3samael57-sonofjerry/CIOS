## Forex LLM Training Pack

LoRA SFT setup for Qwen2.5-Coder-3B on Colab. Use free T4 GPU. Install bitsandbytes, peft, transformers, datasets, trl. Load model in 4-bit. Prepare forex pairs dataset as instruction-response JSONL. Apply LoRA rank 16, alpha 32, dropout 0.05 on q,k,v projections. Train with SFTTrainer, batch 4, grad accum 4, lr 2e-4, 3 epochs. Save adapter only. Merge for inference if needed. Colab cells: pip installs, mount drive, load data, train loop, push to hub. No mainnet keys. Test on sample EURUSD prompts. Total words kept minimal.
