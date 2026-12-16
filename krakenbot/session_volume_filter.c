#include <stdbool.h>

bool session_volume_filter(double volume, double session_avg) {
    if (session_avg <= 0.0) return false;
    double ratio = volume / session_avg;
    return (ratio >= 0.5 && ratio <= 2.0);
}
