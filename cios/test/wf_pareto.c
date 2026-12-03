#include "walkforward.h"

int wf_pareto_gen(const wf_runner *r, int n_obj) {
    if (!r || n_obj < 2) return -1;
    /* paper only: no live */
    for (int i = 0; i < r->n_strats; i++) {
        if (r->strats[i].score[0] > 0.0f)
            r->strats[i].front = 1;
    }
    return 0;
}
