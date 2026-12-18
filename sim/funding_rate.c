double funding_impact(double pos, double rate, double hours) {
    if (pos == 0.0 || rate == 0.0) return 0.0;
    return pos * rate * (hours / 24.0);
}
