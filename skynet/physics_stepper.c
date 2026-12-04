void step_physics(float *pos, float *vel, float dt, float g) {
    *vel += g * dt;
    *pos += *vel * dt;
}
