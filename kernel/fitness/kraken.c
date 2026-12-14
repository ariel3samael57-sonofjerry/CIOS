double kraken_fitness(double ret, double mdd, double cvar) {
    if (mdd <= 0.0) return 0.0;
    double calmar = ret / mdd;
    return calmar * (1.0 - cvar);
}
