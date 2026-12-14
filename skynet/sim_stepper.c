void sim_step(double *pos, double *vel, double acc, double dt) {
    *vel += acc * dt;
    *pos += *vel * dt;
}

int sim_run(double *state, int n, double acc, double dt) {
    for (int i = 0; i < n; i++) sim_step(&state[i*2], &state[i*2+1], acc, dt);
    return n;
}
