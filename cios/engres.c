#include <stdio.h>
#include <string.h>

typedef struct {
    char name[64];
    double value;
    int ok;
} Result;

int export_csv(const Result *results, int count, const char *path) {
    if (!results || count <= 0 || !path) return -1;
    FILE *f = fopen(path, "w");
    if (!f) return -1;
    fprintf(f, "name,value,ok\n");
    for (int i = 0; i < count; i++) {
        fprintf(f, "%s,%.6f,%d\n", results[i].name, results[i].value, results[i].ok);
    }
    fclose(f);
    return 0;
}

int main(void) {
    Result r[] = {
        {"exp_a", 0.123456, 1},
        {"exp_b", 0.789012, 0},
        {"exp_c", 1.000000, 1}
    };
    int n = sizeof(r) / sizeof(r[0]);
    if (export_csv(r, n, "results.csv") != 0) {
        return 1;
    }
    return 0;
}
