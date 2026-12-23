#include <stdint.h>
#include <stddef.h>

typedef struct {
    uint32_t n_factors;
    uint32_t n_runs;
    int8_t *matrix;
} doe_design_t;

int doe_generate_full_factorial(doe_design_t *design, uint32_t n_factors, uint32_t levels_per_factor) {
    if (!design || n_factors == 0 || levels_per_factor < 2) return -1;
    
    uint32_t total_runs = 1;
    for (uint32_t i = 0; i < n_factors; i++) {
        total_runs *= levels_per_factor;
    }

    design->n_factors = n_factors;
    design->n_runs = total_runs;
    design->matrix = (int8_t*)calloc(total_runs * n_factors, sizeof(int8_t));
    if (!design->matrix) return -1;

    for (uint32_t run = 0; run < total_runs; run++) {
        uint32_t temp = run;
        for (uint32_t f = 0; f < n_factors; f++) {
            design->matrix[run * n_factors + f] = (int8_t)(temp % levels_per_factor);
            temp /= levels_per_factor;
        }
    }
    return 0;
}

void doe_free(doe_design_t *design) {
    if (design) {
        free(design->matrix);
        design->matrix = NULL;
        design->n_runs = 0;
        design->n_factors = 0;
    }
}

int doe_get_value(const doe_design_t *design, uint32_t run, uint32_t factor) {
    if (!design || run >= design->n_runs || factor >= design->n_factors) return -1;
    return design->matrix[run * design->n_factors + factor];
}
