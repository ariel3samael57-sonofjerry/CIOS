double cios_fitness_overnight_gap(double close, double next_open) {
    double gap = (next_open - close) / close;
    if (gap < 0) gap = -gap;
    return (gap > 0.02) ? gap * 1.5 : 0.0;
}
