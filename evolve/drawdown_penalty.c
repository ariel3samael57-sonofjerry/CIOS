#include <stdint.h>

double cios_drawdown_penalty(double seq_dd[], size_t n) {
    double pen = 0.0;
    for (size_t i = 0; i < n; i++)
        if (seq_dd[i] > 0.15) pen += (seq_dd[i] - 0.15) * 50.0;
    return pen;
}
