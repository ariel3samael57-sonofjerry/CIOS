#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>

typedef struct {
    const char *name;
    size_t n;
    double *data;
} Dataset;

typedef struct {
    double mean;
    double variance;
    double std_dev;
} Stats;

Stats compute_stats(const Dataset *ds) {
    Stats s = {0.0, 0.0, 0.0};
    if (!ds || ds->n == 0 || !ds->data) return s;

    double sum = 0.0;
    for (size_t i = 0; i < ds->n; i++) {
        sum += ds->data[i];
    }
    s.mean = sum / (double)ds->n;

    double var_sum = 0.0;
    for (size_t i = 0; i < ds->n; i++) {
        double diff = ds->data[i] - s.mean;
        var_sum += diff * diff;
    }
    s.variance = var_sum / (double)ds->n;
    s.std_dev = sqrt(s.variance);

    return s;
}

int run_experiment(const Dataset *ds, const char *output_path) {
    if (!ds || !ds->name || !output_path) return -1;

    Stats s = compute_stats(ds);

    FILE *f = fopen(output_path, "w");
    if (!f) return -1;

    fprintf(f, "dataset=%s\n", ds->name);
    fprintf(f, "n=%zu\n", ds->n);
    fprintf(f, "mean=%.6f\n", s.mean);
    fprintf(f, "variance=%.6f\n", s.variance);
    fprintf(f, "std_dev=%.6f\n", s.std_dev);

    fclose(f);
    return 0;
}

int main(void) {
    double data1[] = {1.0, 2.0, 3.0, 4.0, 5.0};
    Dataset ds1 = {"test_set_1", 5, data1};

    double data2[] = {10.0, 20.0, 30.0};
    Dataset ds2 = {"test_set_2", 3, data2};

    int rc1 = run_experiment(&ds1, "/tmp/exp1.txt");
    int rc2 = run_experiment(&ds2, "/tmp/exp2.txt");

    if (rc1 != 0 || rc2 != 0) {
        fprintf(stderr, "experiment failed\n");
        return 1;
    }

    Stats s1 = compute_stats(&ds1);
    Stats s2 = compute_stats(&ds2);

    if (fabs(s1.mean - 3.0) > 1e-9) {
        fprintf(stderr, "mean check failed for ds1\n");
        return 1;
    }

    if (fabs(s1.variance - 2.0) > 1e-9) {
        fprintf(stderr, "variance check failed for ds1\n");
        return 1;
    }

    if (fabs(s2.mean - 20.0) > 1e-9) {
        fprintf(stderr, "mean check failed for ds2\n");
        return 1;
    }

    if (fabs(s2.variance - 100.0) > 1e-9) {
        fprintf(stderr, "variance check failed for ds2\n");
        return 1;
    }

    printf("OK\n");
    return 0;
}
