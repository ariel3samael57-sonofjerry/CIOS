// paper-only partial profit scaling (no mainnet, no keys)
int paper_scale_partial(double realized_profit_pct) {
    if (realized_profit_pct >= 2.0) return 50;
    if (realized_profit_pct >= 1.0) return 25;
    return 0;
}
