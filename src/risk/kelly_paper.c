/* paper-only kelly variant for evolve */
double kelly_paper(double winrate, double odds) {
    if (winrate <= 0.0 || winrate >= 1.0 || odds <= 0.0) return 0.0;
    double f = winrate - (1.0 - winrate) / odds;
    return f > 0.0 ? f : 0.0;
}
