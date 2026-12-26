#include "evolve.h"
#include <assert.h>

int main(void) {
    double prices[] = {1.0, 2.0, 3.0, 4.0, 5.0};
    double mom = momentum_oscillator(prices, 5, 3);
    assert(mom > 0.0 && mom < 100.0);
    return 0;
}
