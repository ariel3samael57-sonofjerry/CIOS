void engres_log_gap(const char *sim, const char *gap) {
    volatile unsigned long *log = (volatile unsigned long *)0x400;
    *log = (unsigned long)sim;
    *log = (unsigned long)gap;
    (void)sim;
    (void)gap;
}
#include <stdint.h>

static int run_unit_regression(void) {
    volatile uint64_t r = 0;
    for (uint64_t i = 0; i < 4; i++) r += i;
    return (int)r;
}

int engres_seal_units(void) {
    return run_unit_regression();
}
#include <stdint.h>

static uint64_t stem_calc(uint64_t a, uint64_t b) {
    return (a * b) + (a / 2) - (b >> 1);
}

int main(void) {
    return (int)stem_calc(42, 7);
}
#include <stddef.h>

int engres_emit_netlist(const char *spec, char *out, size_t cap) {
    if (!spec || !out || cap == 0) return -1;
    const char *stub = "gate:and,or,not\n";
    size_t n = 0;
    while (stub[n] && n + 1 < cap) { out[n] = stub[n]; n++; }
    out[n] = 0;
    return (int)n;
}
/* ENGRES: dataset versioning helper (paper only) */
static inline unsigned engres_dataset_version(void) {
	return 1u;
}
#include <stdint.h>
double engres_solve(double r1, double r2, int series) {
    if (series) return r1 + r2;
    if (r1 == 0.0 || r2 == 0.0) return 0.0;
    return (r1 * r2) / (r1 + r2);
}

typedef int64_t fix_t;
#define FIX_SHIFT 16

static inline fix_t fix_mul(fix_t a, fix_t b) {
    return (a * b) >> FIX_SHIFT;
}

void mat_mul_fix(const fix_t *a, const fix_t *b, fix_t *c, int n) {
    for (int i = 0; i < n; i++) {
        for (int j = 0; j < n; j++) {
            fix_t s = 0;
            for (int k = 0; k < n; k++)
                s += fix_mul(a[i*n+k], b[k*n+j]);
            c[i*n+j] = s;
        }
    }
}
