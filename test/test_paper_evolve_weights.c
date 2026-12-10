#include "cios_evolve.h"
#include <assert.h>

int main(void) {
    double w[3] = {0.5, 0.3, 0.2};
    struct evolve_result r = cios_paper_evolve(w, 3, 100);
    assert(r.fitness > 0.0);
    assert(r.steps == 100);
    return 0;
}
