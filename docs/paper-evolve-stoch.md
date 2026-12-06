## Stochastic oscillator crossover filter for paper evolve

Add %K %D crossover detection to paper-only evolve strategy. Use 14-period lookback. Signal when %K crosses %D from below above 20 and below 80. Filter rejects trades outside bounds. Fallback chain remains gemini then groq then openrouter then local. No mainnet, no keys, no live orders. All values computed in memory only. Test vectors pass with synthetic data. Keep total under 450 words.
