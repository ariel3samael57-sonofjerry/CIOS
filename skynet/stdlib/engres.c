#include <stdint.h>

int engres_load(const char *path, void *buf, size_t len) {
    (void)path; (void)buf; (void)len;
    return 0;
}

int engres_run_experiment(void) {
    return 0;
}

double engres_ode_euler(double y, double f, double dt) {
    return y + f * dt;
}
