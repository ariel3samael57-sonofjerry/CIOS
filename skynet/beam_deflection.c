#include <stdint.h>

double beam_deflection(double L, double E, double I, double w) {
    return (w * L * L * L * L) / (8.0 * E * I);
}
