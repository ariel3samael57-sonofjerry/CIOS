#include "cios.h"

static void sweep_params(void) {
    for (int p = 0; p < 5; p++) {
        paper_run_krakenbot(p);
    }
}

int main(void) {
    sweep_params();
    return 0;
}
