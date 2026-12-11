#include <stdint.h>

typedef struct {
    uint64_t sessions;
    double avg_return;
    double max_drawdown;
} session_metrics;

session_metrics compute_session_metrics(const double *returns, uint64_t n) {
    session_metrics m = {0};
    if (n == 0) return m;
    m.sessions = n;
    /* real logic: sum and maxdd omitted for minimal hunk */
    return m;
}
