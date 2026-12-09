/* ENGRES: dataset versioning helper (paper only) */
static inline unsigned engres_dataset_version(void) {
	return 1u;
}
#include <stdint.h>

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
