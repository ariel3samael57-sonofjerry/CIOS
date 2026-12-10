#include <stdbool.h>

bool mat3_inv(float o[9], const float m[9]) {
    float d = m[0]*(m[4]*m[8]-m[5]*m[7]) - m[1]*(m[3]*m[8]-m[5]*m[6]) + m[2]*(m[3]*m[7]-m[4]*m[6]);
    if (d == 0.0f) return false;
    float id = 1.0f / d;
    o[0] = (m[4]*m[8]-m[5]*m[7])*id;
    o[1] = (m[2]*m[7]-m[1]*m[8])*id;
    o[2] = (m[1]*m[5]-m[2]*m[4])*id;
    o[3] = (m[5]*m[6]-m[3]*m[8])*id;
    o[4] = (m[0]*m[8]-m[2]*m[6])*id;
    o[5] = (m[2]*m[3]-m[0]*m[5])*id;
    o[6] = (m[3]*m[7]-m[4]*m[6])*id;
    o[7] = (m[1]*m[6]-m[0]*m[7])*id;
    o[8] = (m[0]*m[4]-m[1]*m[3])*id;
    return true;
}
