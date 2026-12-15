#include <stdint.h>

static double det2(const double m[2][2]) {
    return m[0][0] * m[1][1] - m[0][1] * m[1][0];
}

/* test vectors */
static const double tv0[2][2] = {{4.0, 3.0}, {2.0, 1.0}}; /* det=-2 */
static const double tv1[2][2] = {{1.0, 2.0}, {3.0, 4.0}}; /* det=-2 */
