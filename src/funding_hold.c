int should_hold(double fr) {
    if (fr > 0.0005) return 0;
    if (fr < -0.0005) return 1;
    return 1;
}
