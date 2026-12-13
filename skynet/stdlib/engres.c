void engres_matmul_units(double *A, double *B, double *C, int n, double unit_scale) {
  for (int i = 0; i < n; i++) {
    for (int j = 0; j < n; j++) {
      double s = 0.0;
      for (int k = 0; k < n; k++) s += A[i*n+k] * B[k*n+j];
      C[i*n+j] = s * unit_scale;
    }
  }
}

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
