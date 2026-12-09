/* paper-only 2-body stepper; dims: m,kg,s */
void orbital_step(double p1[3], double v1[3], double p2[3], double v2[3], double m1, double m2, double dt) {
    double dx = p2[0] - p1[0], dy = p2[1] - p1[1], dz = p2[2] - p1[2];
    double r2 = dx*dx + dy*dy + dz*dz + 1e-12;
    double r = __builtin_sqrt(r2);
    double f = 6.67430e-11 * m1 * m2 / r2;
    double ax1 = f * dx / (m1 * r), ay1 = f * dy / (m1 * r), az1 = f * dz / (m1 * r);
    double ax2 = -ax1 * m1 / m2, ay2 = -ay1 * m1 / m2, az2 = -az1 * m1 / m2;
    v1[0] += ax1 * dt; v1[1] += ay1 * dt; v1[2] += az1 * dt;
    v2[0] += ax2 * dt; v2[1] += ay2 * dt; v2[2] += az2 * dt;
    p1[0] += v1[0] * dt; p1[1] += v1[1] * dt; p1[2] += v1[2] * dt;
    p2[0] += v2[0] * dt; p2[1] += v2[1] * dt; p2[2] += v2[2] * dt;
}
