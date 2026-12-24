#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct {
    double w1;
    double w2;
    double score;
} SweepResult;

static double evaluate(double w1, double w2) {
    if (w1 < 0.0 || w1 > 1.0 || w2 < 0.0 || w2 > 1.0) return -1.0;
    double sum = w1 + w2;
    if (sum > 1.0) return -1.0;
    return (w1 * 0.8) + (w2 * 0.2);
}

static int compare_results(const void *a, const void *b) {
    const SweepResult *ra = (const SweepResult *)a;
    const SweepResult *rb = (const SweepResult *)b;
    if (ra->score > rb->score) return -1;
    if (ra->score < rb->score) return 1;
    return 0;
}

int main(void) {
    const int steps = 10;
    const double step = 1.0 / steps;
    SweepResult results[steps * steps];
    int count = 0;

    for (int i = 0; i <= steps; i++) {
        for (int j = 0; j <= steps; j++) {
            double w1 = i * step;
            double w2 = j * step;
            double score = evaluate(w1, w2);
            if (score >= 0.0) {
                results[count].w1 = w1;
                results[count].w2 = w2;
                results[count].score = score;
                count++;
            }
        }
    }

    if (count == 0) {
        fprintf(stderr, "No valid configurations found\n");
        return 1;
    }

    qsort(results, count, sizeof(SweepResult), compare_results);

    printf("Sweep complete: %d valid configurations\n", count);
    printf("Best: w1=%.4f, w2=%.4f, score=%.4f\n",
           results[0].w1, results[0].w2, results[0].score);

    FILE *fp = fopen("sweep_results.csv", "w");
    if (!fp) {
        fprintf(stderr, "Failed to open output file\n");
        return 1;
    }
    fprintf(fp, "w1,w2,score\n");
    for (int i = 0; i < count; i++) {
        fprintf(fp, "%.4f,%.4f,%.4f\n", results[i].w1, results[i].w2, results[i].score);
    }
    fclose(fp);

    return 0;
}
