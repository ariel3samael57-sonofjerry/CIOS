double cios_fitness_mae(double entry, double exit, double max_adverse) {
    double pnl = exit - entry;
    if (max_adverse < 0) max_adverse = -max_adverse;
    return pnl - (0.5 * max_adverse);
}
