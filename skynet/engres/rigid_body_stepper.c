void step_rigid2d(float *x, float *y, float *vx, float *vy, float ax, float ay, float dt) {
    *vx += ax * dt;
    *vy += ay * dt;
    *x += *vx * dt;
    *y += *vy * dt;
}
