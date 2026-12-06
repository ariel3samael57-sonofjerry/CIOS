/* paper-only 1D Kalman smoother for price denoising */
double cios_kalman_smooth(double z) {
    static double x = 0.0;
    static double p = 1.0;
    const double q = 1e-4;
    const double r = 1e-2;
    /* predict */
    p += q;
    /* update */
    double k = p / (p + r);
    x += k * (z - x);
    p *= (1.0 - k);
    return x;
}
