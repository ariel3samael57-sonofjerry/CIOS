double paper_fitness(double base, double turnover) {
    const double penalty = 0.05 * turnover;
    return base - penalty;
}
