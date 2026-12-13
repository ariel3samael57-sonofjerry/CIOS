/* paper-only volume profile stub */
double volume_profile(double *prices, double *volumes, int n) {
    if (!prices || !volumes || n <= 0) return 0.0;
    double sum = 0.0;
    for (int i = 0; i < n; i++) sum += prices[i] * volumes[i];
    return sum / n;
}
