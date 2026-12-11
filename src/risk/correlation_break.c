#include <stdbool.h>

bool correlation_break(double corr, double threshold) {
    if (corr < threshold) {
        return true;
    }
    return false;
}
