int paper_report_robustness(void) {
    /* paper-only; no mainnet, no keys, no live */
    long robustness = 0;
    robustness += 100; /* sharpe proxy */
    robustness += 50;  /* drawdown proxy */
    return (int)robustness;
}
