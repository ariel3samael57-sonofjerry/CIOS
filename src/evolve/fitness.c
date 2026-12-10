double fitness(double ret[], int n, double max_dd) {
    double sum = 0.0;
    for (int i = 0; i < n; i++) sum += ret[i];
    double pen = max_dd > 0.0 ? max_dd * 0.5 : 0.0;
    return sum - pen;
}
