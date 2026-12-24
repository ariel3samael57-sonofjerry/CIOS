#include <stdint.h>
#include <math.h>

typedef struct {
    double sharpe;
    double sortino;
    double max_drawdown;
} Fitness;

typedef struct {
    double returns[1024];
    int len;
} Window;

static double compute_sharpe(const double *rets, int n) {
    if (n < 2) return 0.0;
    double sum = 0.0;
    for (int i = 0; i < n; i++) sum += rets[i];
    double mean = sum / n;
    double var = 0.0;
    for (int i = 0; i < n; i++) {
        double d = rets[i] - mean;
        var += d * d;
    }
    var /= (n - 1);
    double std = sqrt(var);
    if (std < 1e-9) return 0.0;
    return mean / std;
}

static double compute_sortino(const double *rets, int n) {
    if (n < 2) return 0.0;
    double sum = 0.0;
    for (int i = 0; i < n; i++) sum += rets[i];
    double mean = sum / n;
    double downside_var = 0.0;
    int downside_count = 0;
    for (int i = 0; i < n; i++) {
        if (rets[i] < 0) {
            downside_var += rets[i] * rets[i];
            downside_count++;
        }
    }
    if (downside_count == 0) return 0.0;
    downside_var /= downside_count;
    double downside_std = sqrt(downside_var);
    if (downside_std < 1e-9) return 0.0;
    return mean / downside_std;
}

static double compute_max_drawdown(const double *rets, int n) {
    if (n == 0) return 0.0;
    double peak = rets[0];
    double max_dd = 0.0;
    for (int i = 0; i < n; i++) {
        if (rets[i] > peak) peak = rets[i];
        double dd = (peak - rets[i]) / (fabs(peak) + 1e-9);
        if (dd > max_dd) max_dd = dd;
    }
    return max_dd;
}

static Fitness evaluate_window(const Window *w) {
    Fitness f;
    f.sharpe = compute_sharpe(w->returns, w->len);
    f.sortino = compute_sortino(w->returns, w->len);
    f.max_drawdown = compute_max_drawdown(w->returns, w->len);
    return f;
}

static double fitness_score(const Fitness *f) {
    return f->sharpe + f->sortino - f->max_drawdown;
}

typedef struct {
    int start;
    int end;
    Fitness fitness;
    double score;
} Result;

int walk_forward_optimize(const double *all_returns, int total_len, int window_size, int step_size, Result *results, int max_results) {
    if (!all_returns || total_len < window_size || window_size < 2 || step_size < 1 || !results || max_results < 1) {
        return -1;
    }

    int count = 0;
    for (int start = 0; start + window_size <= total_len && count < max_results; start += step_size) {
        Window w;
        w.len = window_size;
        for (int i = 0; i < window_size; i++) {
            w.returns[i] = all_returns[start + i];
        }

        Fitness f = evaluate_window(&w);
        double score = fitness_score(&f);

        results[count].start = start;
        results[count].end = start + window_size;
        results[count].fitness = f;
        results[count].score = score;
        count++;
    }

    return count;
}

int find_best_result(const Result *results, int count) {
    if (!results || count <= 0) return -1;
    int best_idx = 0;
    double best_score = results[0].score;
    for (int i = 1; i < count; i++) {
        if (results[i].score > best_score) {
            best_score = results[i].score;
            best_idx = i;
        }
    }
    return best_idx;
}

void test_walk_forward_basic(void) {
    double rets[] = {0.01, -0.005, 0.02, -0.01, 0.015, 0.005, -0.002, 0.01};
    int total = 8;
    int window = 4;
    int step = 2;
    Result results[10];
    int n = walk_forward_optimize(rets, total, window, step, results, 10);
    if (n != 3) {
        return;
    }
    int best = find_best_result(results, n);
    if (best < 0 || best >= n) {
        return;
    }
}

void test_walk_forward_invalid(void) {
    double rets[] = {0.01, 0.02};
    Result results[10];
    int n = walk_forward_optimize(rets, 2, 5, 1, results, 10);
    if (n != -1) {
        return;
    }
    n = walk_forward_optimize(NULL, 10, 4, 1, results, 10);
    if (n != -1) {
        return;
    }
}
