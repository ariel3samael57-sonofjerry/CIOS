#include <stdbool.h>

static bool test_nan_inf(void) {
    volatile double z = 0.0;
    volatile double inf = 1.0 / z;
    volatile double nan = 0.0 / z;
    return (inf > 0.0) && (nan != nan);
}

static bool test_denorm(void) {
    volatile double d = 1e-300;
    return d > 0.0 && d < 1.0;
}

int main(void) {
    if (!test_nan_inf() || !test_denorm())
        return 1;
    return 0;
}
