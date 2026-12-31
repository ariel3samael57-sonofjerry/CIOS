#include <stddef.h>
#include <stdint.h>
#include <stdbool.h>
#include <string.h>
#include <math.h>

#define MAX_SIGNALS 125
#define MAX_CLUSTERS 125
#define CLUSTER_WINDOW_MS 300000

typedef struct {
    int64_t timestamp_ms;
    char symbol[16];
    int direction;
    double pnl;
    bool is_scalp;
    bool is_ensemble;
} signal_t;

typedef struct {
    int64_t start_ms;
    int64_t end_ms;
    int direction;
    int signal_count;
    double total_pnl;
    double expectancy;
    double profit_factor;
    int effective_n;
} cluster_t;

typedef struct {
    int raw_count;
    double raw_expectancy;
    double raw_profit_factor;
    int cluster_count;
    double cluster_expectancy;
    double cluster_profit_factor;
    int effective_n;
} grading_result_t;

static int cmp_signals(const void *a, const void *b) {
    const signal_t *sa = (const signal_t *)a;
    const signal_t *sb = (const signal_t *)b;
    if (sa->timestamp_ms < sb->timestamp_ms) return -1;
    if (sa->timestamp_ms > sb->timestamp_ms) return 1;
    return 0;
}

static bool same_direction_cluster(const signal_t *s1, const signal_t *s2) {
    if (s1->direction != s2->direction) return false;
    if (llabs(s1->timestamp_ms - s2->timestamp_ms) > CLUSTER_WINDOW_MS) return false;
    return true;
}

void cluster_signals(const signal_t *signals, int n_signals,
                     cluster_t *clusters, int *n_clusters) {
    if (n_signals == 0) {
        *n_clusters = 0;
        return;
    }

    signal_t sorted[MAX_SIGNALS];
    memcpy(sorted, signals, n_signals * sizeof(signal_t));
    qsort(sorted, n_signals, sizeof(signal_t), cmp_signals);

    int cluster_idx = 0;
    int i = 0;

    while (i < n_signals && cluster_idx < MAX_CLUSTERS) {
        cluster_t *c = &clusters[cluster_idx];
        c->start_ms = sorted[i].timestamp_ms;
        c->end_ms = sorted[i].timestamp_ms;
        c->direction = sorted[i].direction;
        c->signal_count = 1;
        c->total_pnl = sorted[i].pnl;

        int j = i + 1;
        while (j < n_signals) {
            if (same_direction_cluster(&sorted[i], &sorted[j])) {
                c->signal_count++;
                c->total_pnl += sorted[j].pnl;
                if (sorted[j].timestamp_ms > c->end_ms)
                    c->end_ms = sorted[j].timestamp_ms;
                j++;
            } else {
                break;
            }
        }

        double gross_profit = 0.0, gross_loss = 0.0;
        for (int k = i; k < j; k++) {
            if (sorted[k].pnl > 0) gross_profit += sorted[k].pnl;
            else gross_loss += -sorted[k].pnl;
        }

        c->expectancy = c->total_pnl / c->signal_count;
        c->profit_factor = (gross_loss > 0) ? gross_profit / gross_loss : 0.0;
        c->effective_n = 1;

        cluster_idx++;
        i = j;
    }

    *n_clusters = cluster_idx;
}

void grade_clusters(const cluster_t *clusters, int n_clusters,
                    const signal_t *signals, int n_signals,
                    grading_result_t *result) {
    memset(result, 0, sizeof(grading_result_t));

    result->raw_count = n_signals;

    double raw_gross_profit = 0.0, raw_gross_loss = 0.0;
    double raw_total_pnl = 0.0;
    for (int i = 0; i < n_signals; i++) {
        raw_total_pnl += signals[i].pnl;
        if (signals[i].pnl > 0) raw_gross_profit += signals[i].pnl;
        else raw_gross_loss += -signals[i].pnl;
    }
    result->raw_expectancy = (n_signals > 0) ? raw_total_pnl / n_signals : 0.0;
    result->raw_profit_factor = (raw_gross_loss > 0) ? raw_gross_profit / raw_gross_loss : 0.0;

    result->cluster_count = n_clusters;

    double cluster_gross_profit = 0.0, cluster_gross_loss = 0.0;
    double cluster_total_pnl = 0.0;
    for (int i = 0; i < n_clusters; i++) {
        cluster_total_pnl += clusters[i].total_pnl;
        if (clusters[i].total_pnl > 0) cluster_gross_profit += clusters[i].total_pnl;
        else cluster_gross_loss += -clusters[i].total_pnl;
    }
    result->cluster_expectancy = (n_clusters > 0) ? cluster_total_pnl / n_clusters : 0.0;
    result->cluster_profit_factor = (cluster_gross_loss > 0) ? cluster_gross_profit / cluster_gross_loss : 0.0;

    result->effective_n = n_clusters;
}

void regrade_published(const signal_t *published, int n_published,
                       grading_result_t *result) {
    cluster_t clusters[MAX_CLUSTERS];
    int n_clusters;
    cluster_signals(published, n_published, clusters, &n_clusters);
    grade_clusters(clusters, n_clusters, published, n_published, result);
}

void daily_readout(const grading_result_t *raw, const grading_result_t *clustered,
                   char *buffer, size_t bufsize) {
    snprintf(buffer, bufsize,
             "RAW: count=%d expectancy=%.6f PF=%.3f | "
             "CLUSTERED: count=%d expectancy=%.6f PF=%.3f effective_n=%d",
             raw->raw_count, raw->raw_expectancy, raw->raw_profit_factor,
             clustered->cluster_count, clustered->cluster_expectancy,
             clustered->cluster_profit_factor, clustered->effective_n);
}

bool promotion_gate_pass(const grading_result_t *clustered) {
    return clustered->cluster_expectancy > 0.0 &&
           clustered->cluster_profit_factor > 1.0 &&
           clustered->effective_n >= 30;
}
