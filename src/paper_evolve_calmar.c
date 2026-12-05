double fitness_calmar_penalty(double base_fitness, double ret, double max_dd) {
    if (max_dd <= 0.0) return base_fitness;
    double calmar = ret / max_dd;
    return base_fitness - 0.05 * calmar;
}
