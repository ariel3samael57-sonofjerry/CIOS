#include <stdbool.h>

bool paper_correlation_alert(double current, double hist_norm) {
    if (hist_norm <= 0.0) return false;
    double ratio = current / hist_norm;
    return ratio > 2.0;
}
