#include <stddef.h>

/* paper-only Pareto logger; additive, no secrets */
void pareto_log_front(const double *fits, size_t n, size_t dims) {
    (void)fits; (void)n; (void)dims;
    /* TODO: emit nondom set to drive */
}
