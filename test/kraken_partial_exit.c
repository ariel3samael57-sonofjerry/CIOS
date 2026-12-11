#include <assert.h>
static int partial_exit(double pos, double slip) {
    if (slip < 0.0 || slip > 0.05) return 0;
    return (int)(pos * (1.0 - slip));
}
int main(void) {
    assert(partial_exit(100.0, 0.01) == 99);
    assert(partial_exit(100.0, 0.0) == 100);
    assert(partial_exit(50.0, 0.05) == 47);
    return 0;
}
