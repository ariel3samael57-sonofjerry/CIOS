#include <stdbool.h>
#include <math.h>

/*
 * Basic floating-point comparison primitives for Skynet stdlib.
 * Paper-only numerics. No mainnet, no real wallets, no secrets.
 */

/*
 * fp_eq: Returns true if a and b are exactly equal.
 */
bool fp_eq(double a, double b) {
    return a == b;
}

/*
 * fp_ne: Returns true if a and b are not exactly equal.
 */
bool fp_ne(double a, double b) {
    return a != b;
}

/*
 * fp_lt: Returns true if a is strictly less than b.
 */
bool fp_lt(double a, double b) {
    return a < b;
}

/*
 * fp_le: Returns true if a is less than or equal to b.
 */
bool fp_le(double a, double b) {
    return a <= b;
}

/*
 * fp_gt: Returns true if a is strictly greater than b.
 */
bool fp_gt(double a, double b) {
    return a > b;
}

/*
 * fp_ge: Returns true if a is greater than or equal to b.
 */
bool fp_ge(double a, double b) {
    return a >= b;
}

/*
 * fp_approx_eq: Returns true if a and b are approximately equal within epsilon.
 */
bool fp_approx_eq(double a, double b, double epsilon) {
    return fabs(a - b) <= epsilon;
}
