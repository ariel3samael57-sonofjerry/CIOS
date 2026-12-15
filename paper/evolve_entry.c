int paper_evolve_entry_rsi_filter(double rsi) {
    if (rsi > 70.0) return 0;
    return 1;
}
