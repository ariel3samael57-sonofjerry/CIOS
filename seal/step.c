#include <stdint.h>

/* SEAL time-stepper primitive (freestanding C11) */
double seal_step(double t, double dt) {
    return t + dt;
}
