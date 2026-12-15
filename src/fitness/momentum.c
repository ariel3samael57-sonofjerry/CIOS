double momentum_composite(double *s, int n) {
    double m = 0.0;
    for (int i = 0; i < n; i++) m += s[i] * (n - i);
    return m / n;
}
