double paper_fitness(double profit, double max_dd) {
    double base = profit;
    double penalty = 0.5 * max_dd;
    return base - penalty;
}
