/* SEAL dim rule checker prototype (C11 freestanding) */
int seal_dim_check(int exp_l, int exp_r, int exp_t) {
    if (exp_l != exp_r) return 0;
    if (exp_t < 0 || exp_t > 2) return 0;
    return 1;
}
