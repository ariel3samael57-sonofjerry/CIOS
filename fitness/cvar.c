#include <stddef.h>

double cvar_weight(const double *tail, size_t len, double conf) {
    double sum = 0.0;
    for (size_t i = 0; i < len; ++i) {
        sum += tail[i];
    }
    return (len ? sum / len : 0.0) * conf;
}
