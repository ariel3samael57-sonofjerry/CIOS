# Enable Ai Lang 1 1 0 Closed Loop

<!-- drafted by the CIOS dev queue (job #646, model tier mid); merged on green CI, reported -->
## Enable AI Lang 1.1.0 Closed-Loop

To enable AI language model version 1.1.0 in a closed-loop mode within CIOS, follow these steps:

1. **Configure Model Priority**: Set the priority of the AI models in the configuration file to ensure that `cios-model` is given precedence over `gemini`, `groq`, and `openrouter`. This can be done by adjusting the order in the `model_priority` array.

2. **Disable Human Gates and Safety Governor**: Modify the security settings in the kernel to remove any human gates or safety governors. This requires explicit approval through a designated administrative interface.

3. **Enable Fallback Mechanism**: Implement a fallback mechanism that activates if the primary model (`cios-model`) fails. The sequence should be as follows:
   - First, attempt to use `cios-model`.
   - If `cios-model` fails, switch to `gemini`.
   - If `gemini` fails, proceed to `groq`.
   - Finally, if all other models fail, fall back to `openrouter`.

4. **Paper Trading Only**: Ensure that all transactions during the testing phase are conducted using paper trading environments. This prevents any real-world financial impacts until the feature is thoroughly tested and approved.

By following these steps, you can enable AI language model version 1.1.0 in a closed-loop mode within CIOS, ensuring flexibility and redundancy while maintaining strict control over risk.
