/* paper-only synthetic ticks for evolve stress tests */
static int synth_tick(int step) {
    int base = 10000;
    int drift = (step * 3) % 50;
    int noise = ((step * 7) & 31) - 15;
    return base + drift + noise;
}
