/* Paper Kraken: drawdown penalty weight ablation */
double fitness_ablate(double base, double dd, double w) {
    return base - w * dd;
}
