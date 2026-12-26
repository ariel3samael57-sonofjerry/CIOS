# Telegram Bot Lightweight Models

<!-- drafted by the CIOS dev queue (job #486, model tier mid); merged on green CI, reported -->
## Research: lightweight local models for the Ubuntu Telegram admin bot

The Ubuntu host currently hosts four local GGUF models: Qwen2.5-3B, Llama 3.2 3B, Qwen2.5-1.5B, and SmolLM2-360M. These models serve two distinct roles: the Telegram admin bot writer and the queue local fallback. The writer requires higher fidelity for natural language generation, while the fallback prioritizes speed and low resource consumption for simple routing tasks.

Qwen2.5-3B and Llama 3.2 3B offer the best text quality among the available options. They handle complex instructions well but consume significant memory and CPU cycles. Using either model for the writer ensures high-quality responses for user queries. However, running a 3B model continuously can strain the t3.micro instance, especially if other services are active.

Qwen2.5-1.5B provides a middle ground. It is faster than the 3B variants and uses less memory, making it suitable for the writer if latency is a concern. It maintains acceptable quality for most admin tasks but may struggle with highly complex prompts.

SmolLM2-360M is the smallest and fastest option. It is ideal for the queue local fallback, where the goal is to quickly classify or route messages without generating long-form text. Its low overhead ensures that the system remains responsive even under load.

Recommended routing policy: Assign Qwen2.5-3B or Llama 3.2 3B to the Telegram admin bot writer to maximize response quality. Use SmolLM2-360M for the queue local fallback to handle high-volume, low-complexity tasks efficiently. Avoid using the 1.5B model for the writer unless memory constraints force a downgrade. This separation ensures that the writer has sufficient headroom for detailed generation, while the fallback remains lightweight and fast. Do not download new models or modify the live writer configuration in this job. This documentation is for planning purposes only and does not alter production systems.
