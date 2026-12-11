double cios_fitness_avg_adverse_excursion(double *equity, int n) {
    double sum = 0.0;
    for (int i = 1; i < n; i++) {
        double ae = equity[i-1] - equity[i];
        if (ae > 0) sum += ae;
    }
    return n > 1 ? sum / (n-1) : 0.0;
}
