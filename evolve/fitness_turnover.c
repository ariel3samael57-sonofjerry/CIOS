int paper_evolve_fitness(int base, int turnover) {
    if (turnover > 10) {
        return base - (turnover * 2);
    }
    return base;
}
