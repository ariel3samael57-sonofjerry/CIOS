double kraken_fitness(double drawdown_duration, double cap) {
    if (drawdown_duration > cap) return 0.0;
    return 1.0 - (drawdown_duration / cap);
}
