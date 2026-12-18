# Clarify Repcon Role Vs Reptilian

<!-- drafted by the CIOS dev queue (job #6375, model tier large); merged on green CI, reported -->
## Clarify Repcon role vs Reptilian

Repcon acts as the coordination layer that selects and sequences remote models for documentation and clarification jobs. It applies the defined fallback order beginning with gemini followed by groq then openrouter and finally local execution. Reptilian remains a separate kernel-evolution component that performs additive changes inside Skynet or related modules. The two roles stay distinct so that model routing does not interfere with fitness evaluation or scheduler scoring. All activity occurs only on paper or testnet setups. Acceptance requires real logic inside the target file, tests that fail before the update, and both host gate and CI passing afterward. Evidence takes the form of test output together with the exact diff that produced the result. This separation reduces overlap, limits token waste, and keeps every change minimal and verifiable. Observed job outcomes continue to guide priority between coordination tasks and evolution tasks.
