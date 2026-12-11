double roc_smooth(double v, double p, double a) {
    static double s = 0.0;
    double r = v - p;
    s = a * r + (1.0 - a) * s;
    return s;
}
