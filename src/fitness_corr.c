#include <math.h>
static double corr_penalty(double c) {
    if (c < 0.5) return 0.0;
    return (c - 0.5) * 2.0;
}
