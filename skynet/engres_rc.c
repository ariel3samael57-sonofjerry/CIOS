/* ENGRES RC-filter simulator (freestanding C11) */
static double engres_rc_step(double vin, double *vout, double dt, double rc) {
    double alpha = dt / (rc + dt);
    *vout = *vout + alpha * (vin - *vout);
    return *vout;
}

double engres_simulate(double vin, double dt, double rc, int steps) {
    double vout = 0.0;
    for (int i = 0; i < steps; i++) {
        engres_rc_step(vin, &vout, dt, rc);
    }
    return vout;
}
