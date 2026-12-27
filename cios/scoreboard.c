#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <sys/stat.h>

#define MAX_METRICS 16

typedef struct {
    char name[64];
    char source[64];
    char value[64];
    time_t timestamp;
    int stale;
} Metric;

static int read_metric_file(const char *path, char *value, size_t val_size, time_t *ts) {
    struct stat st;
    if (stat(path, &st) != 0) return -1;
    *ts = st.st_mtime;
    FILE *f = fopen(path, "r");
    if (!f) return -1;
    if (fgets(value, val_size, f) == NULL) { fclose(f); return -1; }
    fclose(f);
    value[strcspn(value, "\n")] = 0;
    return 0;
}

static void add_metric(Metric *m, int *count, const char *name, const char *source, const char *path, time_t now) {
    if (*count >= MAX_METRICS) return;
    Metric *cur = &m[*count];
    strncpy(cur->name, name, sizeof(cur->name)-1);
    strncpy(cur->source, source, sizeof(cur->source)-1);
    time_t ts;
    if (read_metric_file(path, cur->value, sizeof(cur->value), &ts) == 0) {
        cur->timestamp = ts;
        cur->stale = (now - ts) > 300;
    } else {
        strcpy(cur->value, "MISSING");
        cur->timestamp = 0;
        cur->stale = 1;
    }
    (*count)++;
}

int main(int argc, char **argv) {
    const char *base = (argc > 1) ? argv[1] : "/var/lib/cios";
    time_t now = time(NULL);
    Metric metrics[MAX_METRICS];
    int count = 0;

    char path[256];

    snprintf(path, sizeof(path), "%s/queue.db", base);
    add_metric(metrics, &count, "queue_depth", "queue.db", path, now);

    snprintf(path, sizeof(path), "%s/bots_active", base);
    add_metric(metrics, &count, "bots_active", "service_state", path, now);

    snprintf(path, sizeof(path), "%s/guards_status", base);
    add_metric(metrics, &count, "guards_status", "guard_monitor", path, now);

    snprintf(path, sizeof(path), "%s/memory_freshness", base);
    add_metric(metrics, &count, "memory_freshness", "memory_monitor", path, now);

    snprintf(path, sizeof(path), "%s/failure_rate", base);
    add_metric(metrics, &count, "failure_rate", "job_outcomes", path, now);

    snprintf(path, sizeof(path), "%s/false_done_rate", base);
    add_metric(metrics, &count, "false_done_rate", "audit_log", path, now);

    printf("CIOS Scoreboard @ %ld\n", (long)now);
    printf("%-20s %-20s %-15s %-10s %s\n", "METRIC", "SOURCE", "VALUE", "STALE", "TIMESTAMP");
    printf("--------------------------------------------------------------\n");

    for (int i = 0; i < count; i++) {
        char ts_buf[32];
        if (metrics[i].timestamp > 0) {
            struct tm *tm = localtime(&metrics[i].timestamp);
            strftime(ts_buf, sizeof(ts_buf), "%Y-%m-%d %H:%M:%S", tm);
        } else {
            strcpy(ts_buf, "N/A");
        }
        printf("%-20s %-20s %-15s %-10s %s\n",
               metrics[i].name,
               metrics[i].source,
               metrics[i].value,
               metrics[i].stale ? "YES" : "no",
               ts_buf);
    }

    int has_stale = 0;
    for (int i = 0; i < count; i++) {
        if (metrics[i].stale) { has_stale = 1; break; }
    }
    if (has_stale) {
        printf("\nWARNING: Stale or missing inputs detected. Values flagged, not invented.\n");
    }

    return 0;
}
