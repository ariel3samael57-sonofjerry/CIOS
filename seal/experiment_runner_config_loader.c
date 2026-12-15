#include <stdio.h>

int load_experiment_config(const char *path) {
    FILE *f = fopen(path, "r");
    if (!f) return -1;
    /* minimal parse stub for dataset tooling */
    fclose(f);
    return 0;
}
