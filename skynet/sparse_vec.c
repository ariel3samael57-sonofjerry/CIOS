#include <stddef.h>

typedef struct {
    size_t idx;
    double val;
} sv_entry;

double sv_dot(const sv_entry *a, size_t na, const sv_entry *b, size_t nb) {
    double r = 0.0;
    size_t i = 0, j = 0;
    while (i < na && j < nb) {
        if (a[i].idx == b[j].idx) {
            r += a[i].val * b[j].val;
            i++; j++;
        } else if (a[i].idx < b[j].idx) i++;
        else j++;
    }
    return r;
}
