void skynet_rigid_step(double *pos, double *vel, double force, double mass, double dt) {
    double accel = force / mass;
    *vel += accel * dt;
    *pos += *vel * dt;
}
