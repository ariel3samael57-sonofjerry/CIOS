double cios_expectancy(double wr, double aw, double al) {
    if (wr < 0.0) wr = 0.0;
    if (wr > 1.0) wr = 1.0;
    return wr * aw - (1.0 - wr) * al;
}
