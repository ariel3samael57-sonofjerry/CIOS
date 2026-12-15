#include "walkforward.h"

static int months_since_last_opt = 0;

int wf_should_reopt(const struct wf_state *s) {
    if (s->bar % 30 == 0) {
        months_since_last_opt++;
        if (months_since_last_opt >= 1) {
            months_since_last_opt = 0;
            return 1;
        }
    }
    return 0;
}

void wf_run_monthly(struct wf_state *s) {
    if (wf_should_reopt(s))
        wf_optimize(s);
}
