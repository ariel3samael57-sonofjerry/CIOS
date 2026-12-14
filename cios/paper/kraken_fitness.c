double kraken_fitness(double pf, double wr) {
    if (pf < 0.0) pf = 0.0;
    if (wr < 0.0) wr = 0.0;
    if (wr > 1.0) wr = 1.0;
    return 0.65 * pf + 0.35 * wr;
}
