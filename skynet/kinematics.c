#include <math.h>
#include <stdint.h>

typedef struct {
    double x;
    double y;
} Vec2;

typedef struct {
    double l1;
    double l2;
} Arm2D;

Vec2 fk2d(const Arm2D *arm, double a1, double a2) {
    double c1 = cos(a1);
    double s1 = sin(a1);
    double c2 = cos(a1 + a2);
    double s2 = sin(a1 + a2);
    return (Vec2){
        arm->l1 * c1 + arm->l2 * c2,
        arm->l1 * s1 + arm->l2 * s2
    };
}

int ik2d(const Arm2D *arm, const Vec2 *target, double *a1, double *a2) {
    double dx = target->x;
    double dy = target->y;
    double d2 = dx * dx + dy * dy;
    double l1 = arm->l1;
    double l2 = arm->l2;
    double max_r = l1 + l2;
    double min_r = fabs(l1 - l2);
    if (d2 < min_r * min_r || d2 > max_r * max_r) {
        return -1;
    }
    double d = sqrt(d2);
    double cos_a2 = (d2 - l1 * l1 - l2 * l2) / (2.0 * l1 * l2);
    if (cos_a2 > 1.0) cos_a2 = 1.0;
    if (cos_a2 < -1.0) cos_a2 = -1.0;
    double a2_val = acos(cos_a2);
    double a1_val = atan2(dy, dx) - atan2(l2 * sin(a2_val), l1 + l2 * cos(a2_val));
    *a1 = a1_val;
    *a2 = a2_val;
    return 0;
}
