/* SEAL ENGRES dataset loader stub */
int engres_validate(const char *log, unsigned len) {
    if (!log || len < 4) return 0;
    if (log[0] != 'E' || log[1] != 'N') return 0;
    return 1;
}
