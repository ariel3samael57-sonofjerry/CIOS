/* SPDX-License-Identifier: Apache-2.0 */
/* Paper backtest of mean-variance optimization on crypto baskets.
 * Freestanding C11, no libc. Paper/testnet only. */

#include <stddef.h>
#include <stdint.h>
#include <stdbool.h>
#include <math.h>

#define MAX_ASSETS 16
#define MAX_WINDOW 1024
#define MAX_STEPS 4096

typedef struct {
    double returns[MAX_ASSETS][MAX_WINDOW];
    size_t n_assets;
    size_t n_obs;
} ReturnSeries;

typedef struct {
    double weights[MAX_ASSETS];
    double exp_return;
    double variance;
    double sharpe;
} Portfolio;

typedef struct {
    Portfolio history[MAX_STEPS];
    size_t n_steps;
    double total_return;
    double max_drawdown;
    double ann_sharpe;
} BacktestResult;

static void mat_zero(double *m, size_t n) {
    for (size_t i = 0; i < n * n; ++i) m[i] = 0.0;
}

static void mat_copy(double *dst, const double *src, size_t n) {
    for (size_t i = 0; i < n * n; ++i) dst[i] = src[i];
}

static bool cholesky(double *a, size_t n) {
    for (size_t i = 0; i < n; ++i) {
        for (size_t j = 0; j <= i; ++j) {
            double sum = a[i * n + j];
            for (size_t k = 0; k < j; ++k)
                sum -= a[i * n + k] * a[j * n + k];
            if (i == j) {
                if (sum <= 1e-12) return false;
                a[i * n + i] = sqrt(sum);
            } else {
                a[i * n + j] = sum / a[j * n + j];
            }
        }
        for (size_t j = i + 1; j < n; ++j)
            a[i * n + j] = 0.0;
    }
    return true;
}

static void cholesky_solve(const double *l, double *b, size_t n) {
    for (size_t i = 0; i < n; ++i) {
        double sum = b[i];
        for (size_t k = 0; k < i; ++k)
            sum -= l[i * n + k] * b[k];
        b[i] = sum / l[i * n + i];
    }
    for (int i = n - 1; i >= 0; --i) {
        double sum = b[i];
        for (size_t k = i + 1; k < n; ++k)
            sum -= l[k * n + i] * b[k];
        b[i] = sum / l[i * n + i];
    }
}

static bool mean_variance_opt(const ReturnSeries *rs, double risk_aversion,
                              Portfolio *out) {
    size_t n = rs->n_assets;
    if (n == 0 || n > MAX_ASSETS) return false;

    double mu[MAX_ASSETS] = {0};
    double sigma[MAX_ASSETS * MAX_ASSETS] = {0};

    for (size_t i = 0; i < n; ++i) {
        double sum = 0.0;
        for (size_t t = 0; t < rs->n_obs; ++t)
            sum += rs->returns[i][t];
        mu[i] = sum / rs->n_obs;
    }

    for (size_t i = 0; i < n; ++i) {
        for (size_t j = 0; j <= i; ++j) {
            double cov = 0.0;
            for (size_t t = 0; t < rs->n_obs; ++t)
                cov += (rs->returns[i][t] - mu[i]) * (rs->returns[j][t] - mu[j]);
            cov /= (rs->n_obs > 1 ? rs->n_obs - 1 : 1);
            sigma[i * n + j] = cov;
            sigma[j * n + i] = cov;
        }
    }

    double lambda = risk_aversion;
    for (size_t i = 0; i < n; ++i)
        sigma[i * n + i] += lambda;

    if (!cholesky(sigma, n)) return false;

    double w[MAX_ASSETS];
    for (size_t i = 0; i < n; ++i) w[i] = mu[i];
    cholesky_solve(sigma, w, n);

    double sum_w = 0.0;
    for (size_t i = 0; i < n; ++i) sum_w += w[i];
    if (fabs(sum_w) < 1e-12) return false;
    for (size_t i = 0; i < n; ++i) w[i] /= sum_w;

    double exp_ret = 0.0, var = 0.0;
    for (size_t i = 0; i < n; ++i) {
        exp_ret += w[i] * mu[i];
        for (size_t j = 0; j < n; ++j)
            var += w[i] * w[j] * sigma[i * n + j];
    }
    var -= lambda;
    for (size_t i = 0; i < n; ++i) var += w[i] * w[i] * lambda;

    for (size_t i = 0; i < n; ++i) out->weights[i] = w[i];
    out->exp_return = exp_ret;
    out->variance = var > 0 ? var : 0;
    out->sharpe = out->variance > 0 ? exp_ret / sqrt(out->variance) : 0;
    return true;
}

static void compute_stats(const BacktestResult *br, double *ann_return,
                          double *ann_vol, double *sharpe, double *max_dd) {
    if (br->n_steps == 0) {
        *ann_return = *ann_vol = *sharpe = *max_dd = 0;
        return;
    }
    double eq = 1.0;
    double peak = 1.0;
    double dd = 0.0;
    double log_ret_sum = 0.0;
    double log_ret_sq_sum = 0.0;

    for (size_t i = 0; i < br->n_steps; ++i) {
        double r = br->history[i].exp_return;
        eq *= (1.0 + r);
        log_ret_sum += log(1.0 + r);
        log_ret_sq_sum += log(1.0 + r) * log(1.0 + r);
        if (eq > peak) peak = eq;
        double cur_dd = (peak - eq) / peak;
        if (cur_dd > dd) dd = cur_dd;
    }

    double n = (double)br->n_steps;
    *ann_return = exp(log_ret_sum / n * 252.0) - 1.0;
    double daily_vol = sqrt(log_ret_sq_sum / n - (log_ret_sum / n) * (log_ret_sum / n));
    *ann_vol = daily_vol * sqrt(252.0);
    *sharpe = *ann_vol > 0 ? *ann_return / *ann_vol : 0;
    *max_dd = dd;
}

bool backtest_mvo(const ReturnSeries *full_series, size_t lookback,
                  size_t rebalance_freq, double risk_aversion,
                  BacktestResult *out) {
    if (!full_series || !out) return false;
    size_t n = full_series->n_assets;
    size_t T = full_series->n_obs;
    if (n == 0 || T <= lookback) return false;

    out->n_steps = 0;
    out->total_return = 0;
    out->max_drawdown = 0;
    out->ann_sharpe = 0;

    ReturnSeries window = {0};
    window.n_assets = n;

    for (size_t t = lookback; t < T; t += rebalance_freq) {
        if (out->n_steps >= MAX_STEPS) break;

        window.n_obs = lookback;
        for (size_t i = 0; i < n; ++i)
            for (size_t k = 0; k < lookback; ++k)
                window.returns[i][k] = full_series->returns[i][t - lookback + k];

        Portfolio p;
        if (!mean_variance_opt(&window, risk_aversion, &p))
            return false;

        double period_ret = 0.0;
        size_t steps = (t + rebalance_freq < T) ? rebalance_freq : T - t;
        for (size_t i = 0; i < n; ++i) {
            double asset_ret = 0.0;
            for (size_t k = 0; k < steps; ++k)
                asset_ret += full_series->returns[i][t + k];
            period_ret += p.weights[i] * asset_ret;
        }
        p.exp_return = period_ret;

        out->history[out->n_steps++] = p;
    }

    double eq = 1.0;
    for (size_t i = 0; i < out->n_steps; ++i)
        eq *= (1.0 + out->history[i].exp_return);
    out->total_return = eq - 1.0;

    compute_stats(out, &out->ann_sharpe, &out->max_drawdown, &out->ann_sharpe, &out->max_drawdown);
    return true;
}
