#include <math.h>

void skynet_rot2(double theta, double m[2][2]) {
    double c = cos(theta);
    double s = sin(theta);
    m[0][0] = c;
    m[0][1] = -s;
    m[1][0] = s;
    m[1][1] = c;
}
