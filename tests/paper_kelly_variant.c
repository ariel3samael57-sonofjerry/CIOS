#include <stdint.h>
static double kelly_variant(double p, double b) { return p - (1.0 - p) / b; }
int main(void) { return (int)(kelly_variant(0.6, 2.0) * 100); }
