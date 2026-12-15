void skynet_physics_step(double *p, double *v, double dt) {
    *p += *v * dt;
    *v -= 9.81 * dt;
}
