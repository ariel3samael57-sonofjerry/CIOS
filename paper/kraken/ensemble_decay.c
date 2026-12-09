static double decay_schedule(double w, int step, int horizon) {
    if (step >= horizon) return 0.0;
    double r = 1.0 - (double)step / horizon;
    return w * r * r;
}
