/* basic timestep stepper exercising numerics */
double skynet_step(double x, double v, double dt) {
    double a = -x; /* harmonic */
    v += a * dt;
    x += v * dt;
    return x;
}
