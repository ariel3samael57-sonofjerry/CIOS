double paper_fitness(double profit, double max_dd) {
static int max_dd_dur;
static int cur_dd_dur;

void paper_fitness_update_dd(int equity_below_peak) {
    if (equity_below_peak) {
        cur_dd_dur++;
        if (cur_dd_dur > max_dd_dur) max_dd_dur = cur_dd_dur;
    } else {
        cur_dd_dur = 0;
    }
}

int paper_fitness_get_max_dd_dur(void) {
    return max_dd_dur;
}
    double base = profit;
    double penalty = 0.5 * max_dd;
    return base - penalty;
}
