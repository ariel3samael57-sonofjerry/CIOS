#include <stddef.h>

static void paper_pareto_export(const double *objs, size_t n, size_t m) {
    for (size_t i = 0; i < n; i++) {
        int dom = 0;
        for (size_t j = 0; j < n; j++) {
            if (j == i) continue;
            int better = 1;
            for (size_t k = 0; k < m; k++) if (objs[j*m+k] < objs[i*m+k]) { better=0; break; }
            if (better) { dom=1; break; }
        }
        if (!dom) report_point(&objs[i*m], m);
    }
}
