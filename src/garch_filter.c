#include <stdint.h>

double garch11(double omega, double alpha, double beta, double r2, double s2) {
    return omega + alpha * r2 + beta * s2;
}
