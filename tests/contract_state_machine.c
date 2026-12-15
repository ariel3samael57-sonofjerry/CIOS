#include <stdbool.h>

enum contract_state { INIT, DEPLOYED, EXECUTING, FINALIZED };

bool transition(enum contract_state *s, int ev) {
    if (*s == INIT && ev == 1) { *s = DEPLOYED; return true; }
    if (*s == DEPLOYED && ev == 2) { *s = EXECUTING; return true; }
    if (*s == EXECUTING && ev == 3) { *s = FINALIZED; return true; }
    return false;
}

int main(void) {
    enum contract_state st = INIT;
    if (!transition(&st, 1) || st != DEPLOYED) return 1;
    if (!transition(&st, 2) || st != EXECUTING) return 1;
    if (!transition(&st, 3) || st != FINALIZED) return 1;
    return 0;
}
