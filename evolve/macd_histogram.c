// paper-only MACD hist filter for evolve pool
int macd_hist_filter(double h) { return h > 0.0; }
    if (h <= 0.0 || h >= 0.5) return 0;
