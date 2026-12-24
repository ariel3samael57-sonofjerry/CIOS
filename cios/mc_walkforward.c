#include <stdint.h>
#include <stddef.h>
#include <math.h>

typedef struct {
    double mu;
    double sigma;
    uint32_t seed;
} mc_config_t;

typedef struct {
    double prices[256];
    size_t len;
} price_path_t;

typedef struct {
    double total_return;
    double max_drawdown;
    double sharpe;
} backtest_result_t;

static uint64_t xorshift128plus_state[2] = {0x853c49e6748fea9bULL, 0xda3e39cb94b95bdbULL};

static uint64_t xorshift128plus(void) {
    uint64_t s1 = xorshift128plus_state[0];
    const uint64_t s0 = xorshift128plus_state[1];
    xorshift128plus_state[0] = s0;
    s1 ^= s1 << 23;
    xorshift128plus_state[1] = s1 ^ s0 ^ (s1 >> 17) ^ (s0 >> 26);
    return xorshift128plus_state[1] + s0;
}

static double rand_normal(void) {
    double u1 = (double)(xorshift128plus() & 0xFFFFFFFF) / 4294967295.0;
    double u2 = (double)(xorshift128plus() & 0xFFFFFFFF) / 4294967295.0;
    if (u1 < 1e-10) u1 = 1e-10;
    double z0 = sqrt(-2.0 * log(u1)) * cos(2.0 * M_PI * u2);
    return z0;
}

static void generate_path(const mc_config_t *cfg, price_path_t *path) {
    path->len = 256;
    path->prices[0] = 100.0;
    for (size_t i = 1; i < path->len; i++) {
        double z = rand_normal();
        double ret = cfg->mu + cfg->sigma * z;
        path->prices[i] = path->prices[i-1] * exp(ret);
    }
}

static backtest_result_t run_backtest(const price_path_t *path, size_t start, size_t end) {
    backtest_result_t res = {0};
    if (end <= start) return res;
    
    double peak = path->prices[start];
    double max_dd = 0.0;
    double sum_ret = 0.0;
    double sum_sq_ret = 0.0;
    size_t n = end - start;

    for (size_t i = start + 1; i <= end; i++) {
        double p = path->prices[i];
        if (p > peak) peak = p;
        double dd = (peak - p) / peak;
        if (dd > max_dd) max_dd = dd;
        
        double r = log(p / path->prices[i-1]);
        sum_ret += r;
        sum_sq_ret += r * r;
    }

    res.total_return = exp(sum_ret) - 1.0;
    res.max_drawdown = max_dd;
    
    if (n > 1) {
        double mean = sum_ret / n;
        double var = (sum_sq_ret / n) - (mean * mean);
        if (var < 0) var = 0;
        double std = sqrt(var);
        res.sharpe = (std > 1e-9) ? (mean / std) * sqrt(252.0) : 0.0;
    }
    return res;
}

typedef struct {
    double mean_return;
    double mean_sharpe;
    double worst_dd;
    size_t trials;
} stress_summary_t;

stress_summary_t mc_walkforward_stress(const mc_config_t *cfg, size_t trials, size_t window) {
    stress_summary_t summary = {0};
    if (trials == 0 || window == 0 || window > 256) return summary;
    
    double sum_ret = 0.0;
    double sum_sharpe = 0.0;
    double worst_dd = 0.0;

    for (size_t t = 0; t < trials; t++) {
        price_path_t path;
        generate_path(cfg, &path);
        
        size_t start = 0;
        size_t end = window;
        while (end < path.len) {
            backtest_result_t res = run_backtest(&path, start, end);
            sum_ret += res.total_return;
            sum_sharpe += res.sharpe;
            if (res.max_drawdown > worst_dd) worst_dd = res.max_drawdown;
            
            start = end;
            end += window;
        }
    }

    summary.trials = trials;
    summary.mean_return = sum_ret / (double)trials;
    summary.mean_sharpe = sum_sharpe / (double)trials;
    summary.worst_dd = worst_dd;
    return summary;
}

int mc_walkforward_test(void) {
    mc_config_t cfg = {
        .mu = 0.0005,
        .sigma = 0.02,
        .seed = 12345
    };
    
    stress_summary_t s1 = mc_walkforward_stress(&cfg, 100, 50);
    if (s1.trials != 100) return 1;
    if (s1.worst_dd <= 0.0) return 1;
    
    stress_summary_t s2 = mc_walkforward_stress(&cfg, 0, 50);
    if (s2.trials != 0) return 1;
    
    mc_config_t bad_cfg = {
        .mu = 0.0,
        .sigma = 0.0,
        .seed = 1
    };
    stress_summary_t s3 = mc_walkforward_stress(&bad_cfg, 10, 50);
    if (s3.mean_return != 0.0) return 1;
    
    return 0;
}
