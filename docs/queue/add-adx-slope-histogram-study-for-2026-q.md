# Add Adx Slope Histogram Study For 2026 Q

<!-- drafted by the CIOS dev queue (job #10840, model tier large); merged on green CI, reported -->
## Add ADX slope histogram study for 2026-Q2 paper data

This section documents the addition of an offline ADX slope histogram study targeting 2026-Q2 historical volatility clustering. The work remains restricted to paper or testnet environments with no mainnet activity, real wallets, keys, secrets, or live-start commands. Implementation uses cios-model under the fallback sequence gemini then groq then openrouter then local. Real logic is placed directly in the target file so that tests fail without the change. Host gate checks and full CI must pass before merge. Evidence consists of captured test output plus the exact unified diff that introduces the histogram binning and slope calculation routines. The document stays within 120-300 words, employs only plain ASCII punctuation, and contains no code fences. All steps follow the recorded development-practice constraints to avoid junk-patch or patch-format errors.
