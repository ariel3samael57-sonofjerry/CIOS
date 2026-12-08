#include "skynet.h"

int skynet_fp_add(int a, int b) { return a + b; }
int skynet_fp_mul(int a, int b) { return (a * b) >> 16; }
float skynet_fp_add(float a, float b) { return a + b; }
float skynet_fp_sub(float a, float b) { return a - b; }
float skynet_fp_mul(float a, float b) { return a * b; }
float skynet_fp_div(float a, float b) { return b != 0.0f ? a / b : 0.0f; }
