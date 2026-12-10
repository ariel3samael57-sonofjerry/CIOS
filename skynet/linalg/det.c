#include "linalg.h"

double skynet_linalg_det2(double m[2][2]) {
    return m[0][0] * m[1][1] - m[0][1] * m[1][0];
}
#include <skynet/linalg.h>

double skynet_linalg_det2(const double m[2][2]) {
    return m[0][0]*m[1][1] - m[0][1]*m[1][0];
}
