void cios_linalg_step2d(float *p, float *v, float dt, float ax, float ay) {
    v[0] += ax * dt;
    v[1] += ay * dt;
    p[0] += v[0] * dt;
    p[1] += v[1] * dt;
}
