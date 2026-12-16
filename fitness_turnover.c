#include <stdint.h>

double fitness(double ret, double turn) {
    if (turn < 0.0) turn = 0.0;
    return ret - 0.0005 * turn;
}
