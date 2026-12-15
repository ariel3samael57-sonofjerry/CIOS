double cios_fitness(double sharpe, double calmar, double w) {
    if (w < 0.0) w = 0.0;
    if (w > 1.0) w = 1.0;
    return w * sharpe + (1.0 - w) * calmar;
}
