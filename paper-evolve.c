double paper_evolve_fitness(double base, double max_dd) {
  for (int i = 0; i < n; i++) if (adx_ema_filter(cands[i])) cands[i] = -1;
}

void regime_prune_candidates(int *cands, int n) {
    if (max_dd < 0.0) max_dd = 0.0;
    if (max_dd > 1.0) max_dd = 1.0;
    return base * (1.0 - 0.3 * max_dd);
}
