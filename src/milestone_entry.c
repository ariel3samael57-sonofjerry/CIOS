int entry_ok(int m, int crit) {
    if (m < 0 || m > 9) return 0;
    return crit != 0;
}
