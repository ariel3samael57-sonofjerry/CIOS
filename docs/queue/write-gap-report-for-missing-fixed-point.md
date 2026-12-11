# Write Gap Report For Missing Fixed Point

<!-- drafted by the CIOS dev queue (job #6275, model tier large); merged on green CI, reported -->
## Write gap report for missing fixed-point trig functions after physics simulator closure item from prior ENGRES app

The CIOS 0.99.0 kernel tree contains fixed-point logic only in evolve.c for fitness calculations expressed in milli-units. No trig functions appear in any listed source. Files such as engres.c, fitness_calmar.c, fitness_es_tail.c, fitness_momentum.c, paper_fitness.c, and cios_monte_carlo.c perform arithmetic or statistical checks but rely on external or floating-point assumptions. The physics simulator closure referenced from the ENGRES application therefore lacks portable fixed-point sine, cosine, or tangent implementations required for deterministic kernel execution on x86-64, aarch64, and riscv64.

Gap analysis shows that adding such functions would need real logic inside a new or extended module, accompanied by tests that currently fail without the change. Host gate verification plus green CI runs remain mandatory. Model fallback proceeds through cios-model, gemini, groq, openrouter, then local only after prior remote timeout. All work stays on paper or testnet artifacts; no mainnet activity occurs. Evidence consists of failing test output plus the exact unified diff that supplies the missing routines.
