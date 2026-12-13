double paper_fitness_mae(double base, double mae) {
    if (mae < 0.0) mae = 0.0;
    return base / (1.0 + mae);
}
