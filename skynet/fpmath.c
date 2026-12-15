#include <stdint.h>

double skynet_sin(double x) { (void)x; return 0.0; }
double skynet_cos(double x) { (void)x; return 0.0; }
double skynet_sqrt(double x) { (void)x; return 0.0; }
double skynet_fabs(double x) { return x < 0.0 ? -x : x; }

double skynet_fadd(double a, double b) { return a + b; }
double skynet_fsub(double a, double b) { return a - b; }
double skynet_fmul(double a, double b) { return a * b; }
double skynet_fdiv(double a, double b) { return b != 0.0 ? a / b : 0.0; }

float cios_fadd(float a, float b) { return a + b; }
float cios_fmul(float a, float b) { return a * b; }
float cios_fdiv(float a, float b) { return b != 0.0f ? a / b : 0.0f; }
