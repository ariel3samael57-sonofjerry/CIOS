double fitness_weight(double pf, double mdd) {
    if (mdd <= 0.0) return pf;
    return pf / (1.0 + mdd);
}
