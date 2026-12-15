typedef double si_seconds;

static si_seconds sim_time = 0.0;

si_seconds sim_clock_step(si_seconds dt) {
    sim_time += dt;
    return sim_time;
}
