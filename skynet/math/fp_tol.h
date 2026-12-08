#ifndef SKYNET_MATH_FP_TOL_H
#define SKYNET_MATH_FP_TOL_H
static inline int fp_eq_d(double a, double b, double e){return (a>b?a-b:b-a)<e;}
static inline int fp_eq_f(float a, float b, float e){return (a>b?a-b:b-a)<e;}
#endif
