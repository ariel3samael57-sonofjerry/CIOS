void phys_step(float p[2], float v[2], float dt) {
    p[0] += v[0] * dt;
    p[1] += v[1] * dt;
    v[1] -= 9.81f * dt;
}
