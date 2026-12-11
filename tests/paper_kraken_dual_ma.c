#include <assert.h>
static int crossover(int fast, int slow) { return fast > slow; }
int main(void) {
    assert(crossover(12, 10) == 1);
    assert(crossover(9, 11) == 0);
    return 0;
}
