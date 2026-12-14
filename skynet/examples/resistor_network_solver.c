// resistor network solver (Skynet example)
double solve_resistor_network(double r1, double r2, double r3) {
    // series-parallel: (r1 + r2) || r3
    double series = r1 + r2;
    return (series * r3) / (series + r3);
}
