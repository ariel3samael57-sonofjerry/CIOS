/* SEAL physics stub: unit-checked force accumulator */
double force_accum(double f, double m, double a) {
    /* units: N = kg * m/s^2 */
    return f + m * a;
}
