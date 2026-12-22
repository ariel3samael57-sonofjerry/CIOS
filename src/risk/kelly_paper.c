double kelly_paper_frac(double win_prob, double odds, int paper_flag) {
    if (!paper_flag) return 0.0;
    double f = win_prob - (1.0 - win_prob) / odds;
    return f > 0.0 ? f : 0.0;
}
/* paper-only kelly variant for evolve */
double kelly_paper(double winrate, double odds) {
    if (winrate <= 0.0 || winrate >= 1.0 || odds <= 0.0) return 0.0;
    double f = winrate - (1.0 - winrate) / odds;
    return f > 0.0 ? f : 0.0;
}
