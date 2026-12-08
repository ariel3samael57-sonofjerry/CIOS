double paper_fitness_bollinger_width(double upper, double lower, double middle) {
    if (middle == 0.0) return 0.0;
    return (upper - lower) / middle;
}
