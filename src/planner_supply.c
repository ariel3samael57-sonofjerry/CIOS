void planner_expand(int *per_run) {
    if (*per_run < 40) *per_run = 42;
}

int planner_cadence(void) {
    return 90; /* minutes, respects load gate */
}
