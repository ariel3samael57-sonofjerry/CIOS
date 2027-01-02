#include <stdint.h>
#include <stddef.h>

typedef struct {
    double value;
    double uncertainty;
    const char *unit;
} seal_quantity_t;

seal_quantity_t seal_add(seal_quantity_t a, seal_quantity_t b) {
    if (a.unit != b.unit) {
        return (seal_quantity_t){0.0, 0.0, "error"};
    }
    double val = a.value + b.value;
    double unc = (a.uncertainty > b.uncertainty) ? a.uncertainty : b.uncertainty;
    return (seal_quantity_t){val, unc, a.unit};
}

seal_quantity_t seal_mul(seal_quantity_t a, seal_quantity_t b) {
    double val = a.value * b.value;
    double rel_a = (a.value != 0.0) ? a.uncertainty / a.value : 0.0;
    double rel_b = (b.value != 0.0) ? b.uncertainty / b.value : 0.0;
    double rel_total = (rel_a > rel_b) ? rel_a : rel_b;
    double unc = val * rel_total;
    return (seal_quantity_t){val, unc, "derived"};
}

int seal_is_valid(seal_quantity_t q) {
    if (q.unit == NULL) return 0;
    if (q.uncertainty < 0.0) return 0;
    return 1;
}

seal_quantity_t seal_from_double(double v, double u, const char *unit) {
    return (seal_quantity_t){v, u, unit};
}

double seal_to_double(seal_quantity_t q) {
    return q.value;
}

const char * seal_get_unit(seal_quantity_t q) {
    return q.unit;
}

double seal_get_uncertainty(seal_quantity_t q) {
    return q.uncertainty;
}
