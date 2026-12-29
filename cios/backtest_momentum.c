#include <stdint.h>
#include <stddef.h>
#include <string.h>

typedef struct {
    const char *symbol;
    double prices[100];
    size_t len;
} Pair;

typedef struct {
    double returns[100];
    size_t len;
} Series;

static double compute_momentum(const Series *s) {
    if (s->len < 2) return 0.0;
    double sum = 0.0;
    for (size_t i = 0; i < s->len; i++) {
        sum += s->returns[i];
    }
    return sum / (double)s->len;
}

static void compute_returns(const Pair *p, Series *s) {
    s->len = p->len > 0 ? p->len - 1 : 0;
    for (size_t i = 0; i < s->len; i++) {
        if (p->prices[i] == 0.0) {
            s->returns[i] = 0.0;
        } else {
            s->returns[i] = (p->prices[i+1] - p->prices[i]) / p->prices[i];
        }
    }
}

static int compare_momentum(const void *a, const void *b) {
    const Series *sa = *(const Series *const *)a;
    const Series *sb = *(const Series *const *)b;
    double ma = compute_momentum(sa);
    double mb = compute_momentum(sb);
    if (ma < mb) return 1;
    if (ma > mb) return -1;
    return 0;
}

typedef struct {
    double equity;
    size_t top_n;
} BacktestResult;

BacktestResult run_backtest(const Pair *pairs, size_t n_pairs, size_t top_n) {
    BacktestResult res = { .equity = 1.0, .top_n = top_n };
    if (n_pairs == 0 || top_n == 0) return res;
    if (top_n > n_pairs) top_n = n_pairs;

    Series series[10];
    const Series *ptrs[10];
    for (size_t i = 0; i < n_pairs && i < 10; i++) {
        compute_returns(&pairs[i], &series[i]);
        ptrs[i] = &series[i];
    }

    size_t max_len = 0;
    for (size_t i = 0; i < n_pairs && i < 10; i++) {
        if (series[i].len > max_len) max_len = series[i].len;
    }

    for (size_t t = 0; t < max_len; t++) {
        for (size_t i = 0; i < n_pairs && i < 10; i++) {
            if (t >= series[i].len) {
                series[i].returns[t] = 0.0;
            }
        }
        
        // Sort by momentum (descending)
        // Simple insertion sort for small N
        for (size_t i = 1; i < n_pairs && i < 10; i++) {
            const Series *key = ptrs[i];
            size_t j = i - 1;
            while (j < i && compare_momentum(&ptrs[j], &key) > 0) {
                ptrs[j+1] = ptrs[j];
                j--;
            }
            ptrs[j+1] = key;
        }

        double period_return = 0.0;
        for (size_t i = 0; i < top_n; i++) {
            period_return += ptrs[i]->returns[t];
        }
        period_return /= (double)top_n;

        res.equity *= (1.0 + period_return);
    }

    return res;
}

// Test stubs for verification
int test_momentum_basic(void) {
    Pair p1 = { .symbol = "AAA", .len = 3 };
    p1.prices[0] = 100.0;
    p1.prices[1] = 110.0;
    p1.prices[2] = 121.0;

    Pair p2 = { .symbol = "BBB", .len = 3 };
    p2.prices[0] = 100.0;
    p2.prices[1] = 100.0;
    p2.prices[2] = 100.0;

    Pair pairs[2] = { p1, p2 };
    BacktestResult r = run_backtest(pairs, 2, 1);
    
    // p1 has positive momentum, p2 has zero.
    // Top 1 should be p1.
    // Returns for p1: 0.1, 0.1.
    // Equity: 1.0 * (1+0.1) * (1+0.1) = 1.21
    if (r.equity < 1.209 || r.equity > 1.211) return 1;
    return 0;
}

int test_momentum_rotation(void) {
    Pair p1 = { .symbol = "AAA", .len = 4 };
    p1.prices[0] = 100.0;
    p1.prices[1] = 110.0;
    p1.prices[2] = 100.0; // Drop
    p1.prices[3] = 100.0;

    Pair p2 = { .symbol = "BBB", .len = 4 };
    p2.prices[0] = 100.0;
    p2.prices[1] = 100.0;
    p2.prices[2] = 110.0; // Rise
    p2.prices[3] = 121.0;

    Pair pairs[2] = { p1, p2 };
    BacktestResult r = run_backtest(pairs, 2, 1);
    
    // t=0: p1 ret 0.1, p2 ret 0.0. Top: p1. Equity *= 1.1
    // t=1: p1 ret -0.0909, p2 ret 0.1. Top: p2. Equity *= 1.1
    // t=2: p1 ret 0.0, p2 ret 0.1. Top: p2. Equity *= 1.1
    // Final: 1.0 * 1.1 * 1.1 * 1.1 = 1.331
    if (r.equity < 1.330 || r.equity > 1.332) return 1;
    return 0;
}

int main(void) {
    int fail = 0;
    if (test_momentum_basic() != 0) {
        fail = 1;
    }
    if (test_momentum_rotation() != 0) {
        fail = 1;
    }
    return fail;
}
