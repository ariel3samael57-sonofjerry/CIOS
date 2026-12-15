#include "cios.h"

void export_pareto_csv(const pareto_front *front, const char *path) {
    FILE *f = fopen(path, "w");
    if (!f) return;
    for (size_t i = 0; i < front->n; i++) {
        fprintf(f, "%zu", i);
        for (size_t j = 0; j < front->dim; j++)
            fprintf(f, ",%g", front->points[i][j]);
        fputc('\n', f);
    }
    fclose(f);
}
