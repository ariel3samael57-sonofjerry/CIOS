#include <stdint.h>
#include <stddef.h>
#include <string.h>

typedef struct {
    char pair[8];
    int hour;
    uint64_t n;
    double median;
    double p90;
} SpreadSample;

typedef struct {
    SpreadSample samples[288];
    size_t count;
    uint32_t version;
} SpreadModel;

static int pair_index(const char *pair) {
    if (strcmp(pair, "EURUSD") == 0) return 0;
    if (strcmp(pair, "GBPUSD") == 0) return 1;
    if (strcmp(pair, "USDJPY") == 0) return 2;
    if (strcmp(pair, "AUDUSD") == 0) return 3;
    if (strcmp(pair, "USDCAD") == 0) return 4;
    if (strcmp(pair, "USDCHF") == 0) return 5;
    if (strcmp(pair, "NZDUSD") == 0) return 6;
    return -1;
}

static int hour_index(int hour) {
    if (hour < 0 || hour > 23) return -1;
    return hour;
}

static size_t model_index(const char *pair, int hour) {
    int pi = pair_index(pair);
    int hi = hour_index(hour);
    if (pi < 0 || hi < 0) return (size_t)-1;
    return (size_t)pi * 24 + (size_t)hi;
}

static int compare_double(const void *a, const void *b) {
    double da = *(const double *)a;
    double db = *(const double *)b;
    if (da < db) return -1;
    if (da > db) return 1;
    return 0;
}

static double percentile(const double *arr, size_t n, double p) {
    if (n == 0) return 0.0;
    if (n == 1) return arr[0];
    double rank = p * (double)(n - 1);
    size_t lo = (size_t)rank;
    size_t hi = lo + 1;
    if (hi >= n) hi = n - 1;
    double frac = rank - (double)lo;
    return arr[lo] + frac * (arr[hi] - arr[lo]);
}

void spread_model_init(SpreadModel *m) {
    memset(m, 0, sizeof(SpreadModel));
    m->version = 1;
}

int spread_model_add_sample(SpreadModel *m, const char *pair, int hour, double spread) {
    size_t idx = model_index(pair, hour);
    if (idx == (size_t)-1) return -1;
    if (m->count >= 288) return -1;
    
    SpreadSample *s = &m->samples[m->count];
    memcpy(s->pair, pair, 8);
    s->hour = hour;
    s->n = 1;
    s->median = spread;
    s->p90 = spread;
    m->count++;
    return 0;
}

int spread_model_update_stats(SpreadModel *m, const char *pair, int hour, const double *spreads, size_t n) {
    size_t idx = model_index(pair, hour);
    if (idx == (size_t)-1 || n == 0) return -1;
    
    double *sorted = (double *)malloc(n * sizeof(double));
    if (!sorted) return -1;
    
    for (size_t i = 0; i < n; i++) sorted[i] = spreads[i];
    
    // Simple insertion sort for small n
    for (size_t i = 1; i < n; i++) {
        double key = sorted[i];
        size_t j = i;
        while (j > 0 && sorted[j-1] > key) {
            sorted[j] = sorted[j-1];
            j--;
        }
        sorted[j] = key;
    }
    
    double med = percentile(sorted, n, 0.5);
    double p90 = percentile(sorted, n, 0.9);
    
    // Find or create entry
    int found = 0;
    for (size_t i = 0; i < m->count; i++) {
        if (strcmp(m->samples[i].pair, pair) == 0 && m->samples[i].hour == hour) {
            m->samples[i].n += n;
            m->samples[i].median = med;
            m->samples[i].p90 = p90;
            found = 1;
            break;
        }
    }
    
    if (!found && m->count < 288) {
        SpreadSample *s = &m->samples[m->count];
        memcpy(s->pair, pair, 8);
        s->hour = hour;
        s->n = n;
        s->median = med;
        s->p90 = p90;
        m->count++;
    }
    
    free(sorted);
    return 0;
}

const SpreadSample *spread_model_get(const SpreadModel *m, const char *pair, int hour) {
    size_t idx = model_index(pair, hour);
    if (idx == (size_t)-1) return NULL;
    
    for (size_t i = 0; i < m->count; i++) {
        if (strcmp(m->samples[i].pair, pair) == 0 && m->samples[i].hour == hour) {
            return &m->samples[i];
        }
    }
    return NULL;
}

double spread_model_corrected_spread(const SpreadModel *m, const char *pair, int hour, double fixed_spread) {
    const SpreadSample *s = spread_model_get(m, pair, hour);
    if (s && s->n > 0) {
        return s->p90;
    }
    return fixed_spread;
}

void spread_model_free(SpreadModel *m) {
    if (m) {
        memset(m, 0, sizeof(SpreadModel));
    }
}
