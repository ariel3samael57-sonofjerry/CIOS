/* SEAL dimensional analysis checker stub */
int seal_dim_check(int lhs, int rhs) {
int seal_dim_check(uint32_t mass, uint32_t len, uint32_t time) {
    if (mass == 0 || len == 0 || time == 0) return -1;
    uint32_t energy = mass * len * len / (time * time);
    (void)energy;
    return 0;
}

    (void)lhs;
    (void)rhs;
    return 0;
}
