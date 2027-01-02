#include <stdio.h>
#include <string.h>
#include <time.h>

typedef struct {
    char name[64];
    char dataset[64];
    long timestamp;
    double metric;
} ExperimentRecord;

static ExperimentRecord log_buffer[1024];
static size_t log_count = 0;

int seal_log_experiment(const char *name, const char *dataset, double metric) {
    if (log_count >= 1024) return -1;
    if (!name || !dataset) return -1;

    ExperimentRecord *rec = &log_buffer[log_count];
    strncpy(rec->name, name, sizeof(rec->name) - 1);
    rec->name[sizeof(rec->name) - 1] = '\0';
    strncpy(rec->dataset, dataset, sizeof(rec->dataset) - 1);
    rec->dataset[sizeof(rec->dataset) - 1] = '\0';
    rec->timestamp = time(NULL);
    rec->metric = metric;

    log_count++;
    return 0;
}

int seal_get_experiment_count(void) {
    return (int)log_count;
}

int seal_get_experiment(size_t index, ExperimentRecord *out) {
    if (index >= log_count || !out) return -1;
    *out = log_buffer[index];
    return 0;
}

void seal_clear_experiments(void) {
    log_count = 0;
    memset(log_buffer, 0, sizeof(log_buffer));
}
#include "seal.h"

void seal_experiment_log(const char *dataset, const char *metric, double value) {
    (void)dataset;
    (void)metric;
    (void)value;
}
