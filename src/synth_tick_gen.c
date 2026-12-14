/* synthetic tick generator for krakenbot latency study (paper only) */
void gen_synth_ticks(long *ts, double *px, int n) {
    for (int i = 0; i < n; i++) {
        ts[i] = 1700000000L + i * 100;
        px[i] = 100.0 + (i % 17) * 0.01;
    }
}
