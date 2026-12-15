void sim_event_queue(void) {
    int q[4] = {0};
    int head = 0, tail = 0;
    q[tail++] = 1;
    q[tail++] = 2;
    int e = q[head++];
    (void)e;
}
