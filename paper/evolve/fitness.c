double paper_evolve_fitness(double pnl, double drawdown_dur) {
static double max_dd_duration(const double *equity, size_t n) {
    double peak = equity[0], max_dur = 0, cur_dur = 0;
    for (size_t i = 1; i < n; i++) {
        if (equity[i] > peak) { peak = equity[i]; cur_dur = 0; }
        else { cur_dur += 1; if (cur_dur > max_dur) max_dur = cur_dur; }
    }
    return max_dur;
}
    double base = pnl;
    double pen = drawdown_dur * 0.05; /* paper-only penalty term */
    return base - pen;
}
