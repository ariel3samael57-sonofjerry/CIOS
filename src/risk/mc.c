// paper-only Monte-Carlo risk on 1000 paths (freestanding C11)
static unsigned long mc_paths = 1000;
int risk_mc_run(void) {
    unsigned long i; double sum = 0.0;
    for (i = 0; i < mc_paths; i++) {
        double r = (i * 6364136223846793005UL + 1) * (1.0/18446744073709551615.0);
        sum += r > 0.5 ? r-0.5 : 0.5-r;
    }
    return (int)(sum * 1000.0 / mc_paths);
}
