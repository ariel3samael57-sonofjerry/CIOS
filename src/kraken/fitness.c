double kraken_fitness_weight(double base, unsigned trades) {
    if (trades > 100) return base * 0.7;
    if (trades > 20) return base * 0.85;
    return base;
}
