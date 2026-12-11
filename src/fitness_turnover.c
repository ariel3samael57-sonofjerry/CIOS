double kraken_fitness(double base, double turnover, double rate) {
    if (turnover < 0) turnover = 0;
    return base - turnover * rate;
}
