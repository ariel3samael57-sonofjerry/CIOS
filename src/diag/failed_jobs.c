#include <diag.h>

int diag_classify_failed(int kind, int outcome) {
    if (outcome != 0 && kind == 1) return 90; /* smart-contract */
    if (outcome != 0 && kind == 2) return 57; /* doc */
    return 0;
}

void diag_requeue_fixable(void) { /* root cause: scheduler scores */ }
