#include <stdint.h>

typedef struct {
    double annualized_return;
    double max_drawdown;
} CalmarInput;

typedef struct {
    double ratio;
    int valid;
} CalmarResult;

CalmarResult calmar_ratio(const CalmarInput *in) {
    CalmarResult out = {0.0, 0};
    if (!in) return out;

    if (in->max_drawdown <= 0.0) {
        out.ratio = 0.0;
        out.valid = 1;
        return out;
    }

    out.ratio = in->annualized_return / in->max_drawdown;
    out.valid = 1;
    return out;
}
