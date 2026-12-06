# Telegram Bot Conversation

<!-- drafted by the CIOS dev queue (job #482, model tier mid); merged on green CI, reported -->
## Research: improve Ubuntu Telegram admin bot conversation quality

To improve the cios-agent conversation quality, focus on tone, grounding, and mobile readability. The current bot often produces verbose responses that are difficult to read on small screens. Implement a strict character limit of 400 characters per message. If the response exceeds this limit, split it into multiple sequential messages. This prevents Telegram from truncating text and improves user experience.

Grounding requires the bot to cite specific kernel source files when answering technical questions. For example, if a user asks about memory allocation, the bot should reference kernel/heap.c or kernel/pmm.c. This reduces hallucination and builds trust. The prompt should instruct the model to verify facts against the provided source tree before generating text. If the answer is not found in the source code, the bot must state that it does not know.

Tone adjustments should prioritize brevity and directness. Remove conversational filler words like "I hope this helps" or "Certainly." Use plain ASCII punctuation only. Avoid emojis and special characters that may render incorrectly on older devices. The bot should act as a concise technical assistant, not a chat companion.

Context window management is critical. The bot currently loads the entire kernel directory structure into the prompt. This consumes significant tokens and increases latency. Instead, load only the relevant file headers and function signatures. Use a retrieval step to fetch specific file contents only when needed. This reduces token usage and allows for longer conversation histories.

Writer deferrals should be explicit. If the bot cannot execute a command or access a file, it must clearly state the limitation. Do not guess or simulate output. This prevents users from relying on incorrect information.

These changes require prompt engineering and minor logic updates in the agent loop. No production code changes are needed for this research phase. The proposed changes are safe to test in a sandbox environment. Future work should include automated testing of response length and tone consistency. This ensures the bot remains reliable and user-friendly.
