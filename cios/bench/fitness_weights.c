#include <stdio.h>
#include <math.h>

typedef struct {
    double accuracy;
    double latency;
    double cost;
} Metrics;

typedef struct {
    double w_acc;
    double w_lat;
    double w_cost;
} Weights;

static double compute_fitness(const Metrics *m, const Weights *w) {
    double norm_acc = m->accuracy;
    double norm_lat = 1.0 - (m->latency / 1000.0);
    double norm_cost = 1.0 - (m->cost / 100.0);

    if (norm_lat < 0.0) norm_lat = 0.0;
    if (norm_cost < 0.0) norm_cost = 0.0;

    return (w->w_acc * norm_acc) + (w->w_lat * norm_lat) + (w->w_cost * norm_cost);
}

int main(void) {
    Metrics m1 = { .accuracy = 0.95, .latency = 120.0, .cost = 10.0 };
    Metrics m2 = { .accuracy = 0.85, .latency = 50.0, .cost = 5.0 };
    Metrics m3 = { .accuracy = 0.90, .latency = 200.0, .cost = 20.0 };

    Weights w_equal = { .w_acc = 0.33, .w_lat = 0.33, .w_cost = 0.34 };
    Weights w_acc_heavy = { .w_acc = 0.7, .w_lat = 0.15, .w_cost = 0.15 };
    Weights w_cost_heavy = { .w_acc = 0.2, .w_lat = 0.2, .w_cost = 0.6 };

    double f1_eq = compute_fitness(&m1, &w_equal);
    double f2_eq = compute_fitness(&m2, &w_equal);
    double f3_eq = compute_fitness(&m3, &w_equal);

    double f1_acc = compute_fitness(&m1, &w_acc_heavy);
    double f2_acc = compute_fitness(&m2, &w_acc_heavy);
    double f3_acc = compute_fitness(&m3, &w_acc_heavy);

    double f1_cost = compute_fitness(&m1, &w_cost_heavy);
    double f2_cost = compute_fitness(&m2, &w_cost_heavy);
    double f3_cost = compute_fitness(&m3, &w_cost_heavy);

    printf("Benchmark: Fitness Weighting Schemes (Paper Only)\n");
    printf("---------------------------------------------------\n");

    printf("Scheme: Equal Weights (0.33/0.33/0.34)\n");
    printf("  Model 1 (Acc:0.95, Lat:120ms, Cost:$10): Fitness=%.4f\n", f1_eq);
    printf("  Model 2 (Acc:0.85, Lat:50ms, Cost:$5):  Fitness=%.4f\n", f2_eq);
    printf("  Model 3 (Acc:0.90, Lat:200ms, Cost:$20): Fitness=%.4f\n", f3_eq);
    printf("  Winner: Model %d\n", (f1_eq > f2_eq && f1_eq > f3_eq) ? 1 : ((f2_eq > f3_eq) ? 2 : 3));
    printf("\n");

    printf("Scheme: Accuracy Heavy (0.70/0.15/0.15)\n");
    printf("  Model 1 (Acc:0.95, Lat:120ms, Cost:$10): Fitness=%.4f\n", f1_acc);
    printf("  Model 2 (Acc:0.85, Lat:50ms, Cost:$5):  Fitness=%.4f\n", f2_acc);
    printf("  Model 3 (Acc:0.90, Lat:200ms, Cost:$20): Fitness=%.4f\n", f3_acc);
    printf("  Winner: Model %d\n", (f1_acc > f2_acc && f1_acc > f3_acc) ? 1 : ((f2_acc > f3_acc) ? 2 : 3));
    printf("\n");

    printf("Scheme: Cost Heavy (0.20/0.20/0.60)\n");
    printf("  Model 1 (Acc:0.95, Lat:120ms, Cost:$10): Fitness=%.4f\n", f1_cost);
    printf("  Model 2 (Acc:0.85, Lat:50ms, Cost:$5):  Fitness=%.4f\n", f2_cost);
    printf("  Model 3 (Acc:0.90, Lat:200ms, Cost:$20): Fitness=%.4f\n", f3_cost);
    printf("  Winner: Model %d\n", (f1_cost > f2_cost && f1_cost > f3_cost) ? 1 : ((f2_cost > f3_cost) ? 2 : 3));
    printf("\n");

    /* Assertions for test verification */
    if (!(f1_acc > f2_acc)) {
        fprintf(stderr, "FAIL: Accuracy-heavy scheme should favor Model 1 over Model 2\n");
        return 1;
    }
    if (!(f2_cost > f1_cost)) {
        fprintf(stderr, "FAIL: Cost-heavy scheme should favor Model 2 over Model 1\n");
        return 1;
    }
    if (!(f1_eq > f3_eq)) {
        fprintf(stderr, "FAIL: Equal scheme should favor Model 1 over Model 3\n");
        return 1;
    }

    /* Verify normalization bounds */
    Metrics extreme = { .accuracy = 1.0, .latency = 0.0, .cost = 0.0 };
    Weights w_test = { .w_acc = 1.0, .w_lat = 0.0, .w_cost = 0.0 };
    double f_extreme = compute_fitness(&extreme, &w_test);
    if (fabs(f_extreme - 1.0) > 1e-9) {
        fprintf(stderr, "FAIL: Perfect metrics should yield fitness 1.0, got %.6f\n", f_extreme);
        return 1;
    }

    Metrics worst = { .accuracy = 0.0, .latency = 1000.0, .cost = 100.0 };
    double f_worst = compute_fitness(&worst, &w_test);
    if (fabs(f_worst - 0.0) > 1e-9) {
        fprintf(stderr, "FAIL: Worst metrics should yield fitness 0.0, got %.6f\n", f_worst);
        return 1;
    }

    printf("All assertions passed.\n");
    return 0;
}
