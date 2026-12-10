#include <stdint.h>

double skynet_fadd(double a, double b) { return a + b; }
double skynet_fmul(double a, double b) { return a * b; }
double skynet_fdiv(double a, double b) { return a / b; }
double skynet_fsqrt(double x) { return __builtin_sqrt(x); }
