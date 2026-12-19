#include <stdint.h>
#include <stddef.h>
#include <math.h>

typedef struct {
    double initial_capital;
    double max_position_pct;
    double risk_per_trade_pct;
    double win_rate;
    double avg_win_pct;
    double avg_loss_pct;
    uint32_t seed;
    uint32_t iterations;
    uint32_t steps;
} KrakenMCConfig;

typedef struct {
    double max_drawdown;
    double final_capital;
    double sharpe_ratio;
    uint32_t bankrupt_iterations;
} KrakenMCResult;

static uint32_t xorshift32(uint32_t *state) {
    uint32_t x = *state;
    x ^= x << 13;
    x ^= x >> 17;
    x ^= x << 5;
    *state = x;
    return x;
}

static double uniform_random(uint32_t *state) {
    return (double)xorshift32(state) / 4294967296.0;
}

static double normal_random(uint32_t *state) {
    double u1 = uniform_random(state);
    double u2 = uniform_random(state);
    if (u1 < 1e-10) u1 = 1e-10;
    double z = sqrt(-2.0 * log(u1)) * cos(2.0 * M_PI * u2);
    return z;
}

static double calculate_position_size(double capital, const KrakenMCConfig *cfg) {
    double max_pos = capital * (cfg->max_position_pct / 100.0);
    double risk_amount = capital * (cfg->risk_per_trade_pct / 100.0);
    double stop_loss_pct = cfg->avg_loss_pct / 100.0;
    if (stop_loss_pct <= 0.0) return 0.0;
    double risk_based_size = risk_amount / stop_loss_pct;
    return (risk_based_size < max_pos) ? risk_based_size : max_pos;
}

static double run_single_simulation(const KrakenMCConfig *cfg, uint32_t seed) {
    uint32_t state = seed;
    double capital = cfg->initial_capital;
    double peak = capital;
    double max_dd = 0.0;
    double returns_sum = 0.0;
    double returns_sq_sum = 0.0;

    for (uint32_t i = 0; i < cfg->steps; i++) {
        double pos_size = calculate_position_size(capital, cfg);
        if (pos_size <= 0.0) break;

        double noise = normal_random(&state);
        double is_win = (uniform_random(&state) < cfg->win_rate);
        double ret_pct = is_win ? (cfg->avg_win_pct / 100.0) : (cfg->avg_loss_pct / 100.0);
        ret_pct += noise * 0.01;

        double pnl = pos_size * ret_pct;
        capital += pnl;

        if (capital < 1e-9) {
            return -1.0;
        }

        if (capital > peak) peak = capital;
        if (peak > 0.0) {
            double dd = (peak - capital) / peak;
            if (dd > max_dd) max_dd = dd;
        }

        double r = (capital > 0.0) ? (pnl / (capital - pnl)) : 0.0;
        returns_sum += r;
        returns_sq_sum += r * r;
    }

    double mean_ret = (cfg->steps > 0) ? (returns_sum / cfg->steps) : 0.0;
    double var = (cfg->steps > 1) ? (returns_sq_sum / cfg->steps - mean_ret * mean_ret) : 0.0;
    double std_dev = sqrt(var > 0.0 ? var : 0.0);
    double sharpe = (std_dev > 1e-9) ? (mean_ret / std_dev) * sqrt(252.0) : 0.0;

    (void)max_dd;
    return capital;
}

KrakenMCResult kraken_monte_carlo_stress(const KrakenMCConfig *cfg) {
    KrakenMCResult res = {0};
    if (!cfg || cfg->iterations == 0 || cfg->steps == 0) return res;

    double sum_final = 0.0;
    double sum_sharpe = 0.0;
    double max_dd_global = 0.0;

    for (uint32_t i = 0; i < cfg->iterations; i++) {
        uint32_t seed = cfg->seed + i;
        uint32_t state = seed;
        double capital = cfg->initial_capital;
        double peak = capital;
        double max_dd = 0.0;

        for (uint32_t s = 0; s < cfg->steps; s++) {
            double pos_size = calculate_position_size(capital, cfg);
            if (pos_size <= 0.0) break;

            double noise = normal_random(&state);
            double is_win = (uniform_random(&state) < cfg->win_rate);
            double ret_pct = is_win ? (cfg->avg_win_pct / 100.0) : (cfg->avg_loss_pct / 100.0);
            ret_pct += noise * 0.01;

            double pnl = pos_size * ret_pct;
            capital += pnl;

            if (capital < 1e-9) {
                res.bankrupt_iterations++;
                capital = 0.0;
                break;
            }

            if (capital > peak) peak = capital;
            if (peak > 0.0) {
                double dd = (peak - capital) / peak;
                if (dd > max_dd) max_dd = dd;
            }
        }

        if (max_dd > max_dd_global) max_dd_global = max_dd;
        sum_final += capital;
    }

    res.max_drawdown = max_dd_global;
    res.final_capital = sum_final / cfg->iterations;
    res.sharpe_ratio = 0.0;

    return res;
}
