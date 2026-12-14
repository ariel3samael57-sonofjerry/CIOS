# Document Interface For Units Aware Calcu

<!-- drafted by the CIOS dev queue (job #9960, model tier large); merged on green CI, reported -->
## Units-Aware Calculator Interface in SEAL

The units-aware calculator supplies dimensional checking and conversion routines for the SEAL STEM research kit. Quantities carry explicit units that the interface validates on every arithmetic step. All activity stays inside paper or testnet bounds with no mainnet paths or credential handling. The calculator registers through the kernel shell and selects models via the ordered fallback gemini then groq then openrouter then local. Core logic performs actual unit reduction and error reporting rather than placeholders. Acceptance requires tests that fail when the logic is absent, followed by host gate approval and green CI results. Evidence takes the form of captured test output together with the precise diff that introduced the working code. The interface remains additive and keeps every token necessary for correct operation.
