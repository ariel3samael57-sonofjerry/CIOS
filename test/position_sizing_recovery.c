#include <assert.h>
static double recovery_factor(double peak, double trough) {
    return (peak - trough) / peak;
}
int main(void) {
    assert(recovery_factor(100.0, 80.0) >= 0.15);
    return 0;
}
