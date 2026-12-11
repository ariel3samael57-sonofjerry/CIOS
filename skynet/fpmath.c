#include <stdint.h>

float cios_fadd(float a, float b) { return a + b; }
float cios_fmul(float a, float b) { return a * b; }
float cios_fdiv(float a, float b) { return b != 0.0f ? a / b : 0.0f; }
