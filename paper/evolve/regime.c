/* paper-only regime-switch fitness */
double regime_fitness(double base, int regime) {
    if (regime) return base * 1.25;
    return base * 0.8;
}
