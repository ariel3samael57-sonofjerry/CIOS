#include <math.h>
#include <string.h>

typedef struct {
    double prices[100];
    int n;
} Series;

double compute_stop_loss(const Series *s, int window) {
    if (!s || s->n < window + 1) return 0.0;
    double max_loss = 0.0;
    for (int i = 0; i + window < s->n; i++) {
        double peak = s->prices[i];
        for (int j = i; j < i + window; j++) {
            if (s->prices[j] > peak) peak = s->prices[j];
            double loss = (peak - s->prices[j]) / peak;
            if (loss > max_loss) max_loss = loss;
        }
    }
    return max_loss;
}

int optimize_stop_loss(const Series *s, double *optimal_sl, int *optimal_window) {
    if (!s || !optimal_sl || !optimal_window) return -1;
    double best_score = -1.0;
    int best_w = 0;
    double best_sl = 0.0;
    for (int w = 5; w <= 50; w += 5) {
        double sl = compute_stop_loss(s, w);
        double score = 1.0 / (1.0 + sl);
        if (score > best_score) {
            best_score = score;
            best_w = w;
            best_sl = sl;
        }
    }
    *optimal_sl = best_sl;
    *optimal_window = best_w;
    return 0;
}

int main(void) {
    Series s = {0};
    s.n = 10;
    for (int i = 0; i < 10; i++) s.prices[i] = 100.0 + i;
    double sl;
    int w;
    optimize_stop_loss(&s, &sl, &w);
    return 0;
}
