#include <stdio.h>
#include <stdlib.h>

typedef struct {
    char *name;
    int rows;
    int cols;
} Dataset;

Dataset *dataset_load(const char *path) {
    FILE *f = fopen(path, "r");
    if (!f) return NULL;

    int rows = 0, cols = 0;
    char line[1024];

    if (fgets(line, sizeof(line), f)) {
        for (int i = 0; line[i]; i++) {
            if (line[i] == ',') cols++;
        }
        cols++;
        rows++;
    }

    while (fgets(line, sizeof(line), f)) {
        rows++;
    }

    fclose(f);

    Dataset *ds = malloc(sizeof(Dataset));
    if (!ds) return NULL;

    ds->name = strdup(path);
    ds->rows = rows;
    ds->cols = cols;

    return ds;
}

void dataset_free(Dataset *ds) {
    if (ds) {
        free(ds->name);
        free(ds);
    }
}
