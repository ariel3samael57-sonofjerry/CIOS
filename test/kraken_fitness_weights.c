#include <assert.h>

static int mo_fitness(double w1, double w2, double w3) {
    return (int)(w1*100 + w2*50 + w3*25);
}

int main(void) {
    assert(mo_fitness(0.5, 0.3, 0.2) == 72);
    assert(mo_fitness(1.0, 0.0, 0.0) == 100);
    assert(mo_fitness(0.0, 1.0, 0.0) == 50);
    return 0;
}
