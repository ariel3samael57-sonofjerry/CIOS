#include "proposer.h"
#include "gates.h"

void weekly_self_test(void) {
    candidate_t c = propose_opportunity();
    gate_verdicts v = run_gates_A_F(c);
    mini_walk_result r = walk_forward(c, pinned_snapshot);
    verdict_report(c, v, r);
    if (!accept(r)) journal_reject(c, v);
}

int main(void) {
    if (!repro_cot_oracle()) return 1;
    weekly_self_test();
    return 0;
}
