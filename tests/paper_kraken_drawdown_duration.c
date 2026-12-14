#include <stdbool.h>

static int max_drawdown_duration(const int* equity, int n) {
    int max_dur = 0, cur_dur = 0;
    for (int i = 1; i < n; i++) {
        if (equity[i] < equity[i-1]) cur_dur++;
        else { if (cur_dur > max_dur) max_dur = cur_dur; cur_dur = 0; }
    }
    if (cur_dur > max_dur) max_dur = cur_dur;
    return max_dur;
}

bool test_drawdown_duration_paper(void) {
    int eq[6] = {100, 95, 90, 92, 88, 87};
    return max_drawdown_duration(eq, 6) == 3;
}
