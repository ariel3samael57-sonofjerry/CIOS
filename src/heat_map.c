#include <stdint.h>

/* paper-only multi-asset correlation heat-map */
void cios_heat_map(uint32_t n_assets, const double *cov, double *heat) {
    for (uint32_t i = 0; i < n_assets; i++) {
        for (uint32_t j = 0; j < n_assets; j++) {
            double v = cov[i * n_assets + j];
            heat[i * n_assets + j] = (v < 0.0) ? -v : v;
        }
    }
}
