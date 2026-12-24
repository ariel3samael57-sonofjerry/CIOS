#include <stdint.h>
#include <stddef.h>

typedef struct {
    double *grid;
    size_t width;
    size_t height;
} ThermalGrid;

void thermal_init(ThermalGrid *g, size_t w, size_t h) {
    g->width = w;
    g->height = h;
    g->grid = (double *)calloc(w * h, sizeof(double));
}

void thermal_free(ThermalGrid *g) {
    if (g->grid) {
        free(g->grid);
        g->grid = NULL;
    }
}

void thermal_step(ThermalGrid *g, double alpha, double dt) {
    double *next = (double *)malloc(g->width * g->height * sizeof(double));
    for (size_t y = 0; y < g->height; y++) {
        for (size_t x = 0; x < g->width; x++) {
            size_t idx = y * g->width + x;
            double center = g->grid[idx];
            double lap = 0.0;
            if (x > 0) lap += g->grid[idx - 1] - center;
            if (x < g->width - 1) lap += g->grid[idx + 1] - center;
            if (y > 0) lap += g->grid[idx - g->width] - center;
            if (y < g->height - 1) lap += g->grid[idx + g->width] - center;
            next[idx] = center + alpha * dt * lap;
        }
    }
    for (size_t i = 0; i < g->width * g->height; i++) {
        g->grid[i] = next[i];
    }
    free(next);
}

double thermal_get(const ThermalGrid *g, size_t x, size_t y) {
    if (x >= g->width || y >= g->height) return 0.0;
    return g->grid[y * g->width + x];
}
