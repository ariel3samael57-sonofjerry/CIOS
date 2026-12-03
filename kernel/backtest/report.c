/* CIOS backtest equity curve and statistics report generator */
/* Paper/testnet only. No mainnet, no real wallets, no secrets. */

#include <stdint.h>
#include <stddef.h>

#ifndef CIOS_BACKTEST_REPORT_H
#define CIOS_BACKTEST_REPORT_H

#ifdef __cplusplus
extern "C" {
#endif

typedef struct {
    uint64_t timestamp;
    double equity;
    double drawdown;
} equity_point_t;

typedef struct {
    equity_point_t *points;
    size_t count;
    size_t capacity;
} equity_curve_t;

typedef struct {
    double total_return;
    double annualized_return;
    double volatility;
    double sharpe_ratio;
    double sortino_ratio;
    double max_drawdown;
    double max_drawdown_duration;
    double calmar_ratio;
    uint64_t start_time;
    uint64_t end_time;
    size_t num_trades;
    double win_rate;
    double profit_factor;
} backtest_stats_t;

typedef struct {
    equity_curve_t *curves;
    backtest_stats_t *stats;
    size_t num_folds;
} walk_forward_result_t;

int equity_curve_init(equity_curve_t *curve, size_t initial_capacity);
void equity_curve_free(equity_curve_t *curve);
int equity_curve_add(equity_curve_t *curve, uint64_t timestamp, double equity);
int equity_curve_compute_drawdowns(equity_curve_t *curve);

int backtest_compute_stats(const equity_curve_t *curve, backtest_stats_t *stats);
int backtest_generate_csv(const equity_curve_t *curve, const char *filename);
int backtest_generate_stats_csv(const backtest_stats_t *stats, const char *filename);

int walk_forward_init(walk_forward_result_t *wf, size_t num_folds);
void walk_forward_free(walk_forward_result_t *wf);
int walk_forward_add_fold(walk_forward_result_t *wf, const equity_curve_t *curve, const backtest_stats_t *stats);
int walk_forward_generate_summary_csv(const walk_forward_result_t *wf, const char *filename);

#ifdef __cplusplus
}
#endif

#endif

/* Implementation */

#include <string.h>
#include <math.h>

#ifndef M_PI
#define M_PI 3.14159265358979323846
#endif

int equity_curve_init(equity_curve_t *curve, size_t initial_capacity) {
    if (!curve || initial_capacity == 0) return -1;
    curve->points = (equity_point_t *)malloc(initial_capacity * sizeof(equity_point_t));
    if (!curve->points) return -1;
    curve->count = 0;
    curve->capacity = initial_capacity;
    return 0;
}

void equity_curve_free(equity_curve_t *curve) {
    if (curve && curve->points) {
        free(curve->points);
        curve->points = NULL;
        curve->count = 0;
        curve->capacity = 0;
    }
}

int equity_curve_add(equity_curve_t *curve, uint64_t timestamp, double equity) {
    if (!curve || curve->count >= curve->capacity) {
        size_t new_cap = curve->capacity ? curve->capacity * 2 : 1024;
        equity_point_t *new_points = (equity_point_t *)realloc(curve->points, new_cap * sizeof(equity_point_t));
        if (!new_points) return -1;
        curve->points = new_points;
        curve->capacity = new_cap;
    }
    curve->points[curve->count].timestamp = timestamp;
    curve->points[curve->count].equity = equity;
    curve->points[curve->count].drawdown = 0.0;
    curve->count++;
    return 0;
}

int equity_curve_compute_drawdowns(equity_curve_t *curve) {
    if (!curve || curve->count == 0) return -1;
    double peak = curve->points[0].equity;
    for (size_t i = 0; i < curve->count; i++) {
        if (curve->points[i].equity > peak) {
            peak = curve->points[i].equity;
        }
        if (peak > 0.0) {
            curve->points[i].drawdown = (peak - curve->points[i].equity) / peak;
        } else {
            curve->points[i].drawdown = 0.0;
        }
    }
    return 0;
}

int backtest_compute_stats(const equity_curve_t *curve, backtest_stats_t *stats) {
    if (!curve || !stats || curve->count < 2) return -1;

    memset(stats, 0, sizeof(backtest_stats_t));
    stats->start_time = curve->points[0].timestamp;
    stats->end_time = curve->points[curve->count - 1].timestamp;

    double start_equity = curve->points[0].equity;
    double end_equity = curve->points[curve->count - 1].equity;
    stats->total_return = (end_equity - start_equity) / start_equity;

    double *returns = (double *)malloc((curve->count - 1) * sizeof(double));
    if (!returns) return -1;

    for (size_t i = 1; i < curve->count; i++) {
        double prev = curve->points[i - 1].equity;
        double curr = curve->points[i].equity;
        returns[i - 1] = (curr - prev) / prev;
    }

    double mean_return = 0.0;
    for (size_t i = 0; i < curve->count - 1; i++) {
        mean_return += returns[i];
    }
    mean_return /= (curve->count - 1);

    double variance = 0.0;
    double downside_variance = 0.0;
    size_t downside_count = 0;
    for (size_t i = 0; i < curve->count - 1; i++) {
        double diff = returns[i] - mean_return;
        variance += diff * diff;
        if (returns[i] < 0) {
            downside_variance += returns[i] * returns[i];
            downside_count++;
        }
    }
    variance /= (curve->count - 1);
    stats->volatility = sqrt(variance) * sqrt(252.0 * 24.0 * 60.0);

    double risk_free = 0.02 / (252.0 * 24.0 * 60.0);
    double excess_return = mean_return - risk_free;
    if (stats->volatility > 0) {
        stats->sharpe_ratio = (excess_return * sqrt(252.0 * 24.0 * 60.0)) / stats->volatility;
    }

    if (downside_count > 0) {
        double downside_dev = sqrt(downside_variance / downside_count) * sqrt(252.0 * 24.0 * 60.0);
        if (downside_dev > 0) {
            stats->sortino_ratio = (excess_return * sqrt(252.0 * 24.0 * 60.0)) / downside_dev;
        }
    }

    equity_curve_compute_drawdowns((equity_curve_t *)curve);
    double max_dd = 0.0;
    for (size_t i = 0; i < curve->count; i++) {
        if (curve->points[i].drawdown > max_dd) {
            max_dd = curve->points[i].drawdown;
        }
    }
    stats->max_drawdown = max_dd;

    if (max_dd > 0) {
        stats->calmar_ratio = (stats->total_return * 252.0 * 24.0 * 60.0 / (curve->count - 1)) / max_dd;
    }

    stats->annualized_return = pow(1.0 + stats->total_return, (252.0 * 24.0 * 60.0) / (curve->count - 1)) - 1.0;

    free(returns);
    return 0;
}

int backtest_generate_csv(const equity_curve_t *curve, const char *filename) {
    if (!curve || !filename) return -1;
    FILE *f = fopen(filename, "w");
    if (!f) return -1;

    fprintf(f, "timestamp,equity,drawdown\n");
    for (size_t i = 0; i < curve->count; i++) {
        fprintf(f, "%llu,%.8f,%.8f\n",
                (unsigned long long)curve->points[i].timestamp,
                curve->points[i].equity,
                curve->points[i].drawdown);
    }
    fclose(f);
    return 0;
}

int backtest_generate_stats_csv(const backtest_stats_t *stats, const char *filename) {
    if (!stats || !filename) return -1;
    FILE *f = fopen(filename, "w");
    if (!f) return -1;

    fprintf(f, "metric,value\n");
    fprintf(f, "total_return,%.8f\n", stats->total_return);
    fprintf(f, "annualized_return,%.8f\n", stats->annualized_return);
    fprintf(f, "volatility,%.8f\n", stats->volatility);
    fprintf(f, "sharpe_ratio,%.8f\n", stats->sharpe_ratio);
    fprintf(f, "sortino_ratio,%.8f\n", stats->sortino_ratio);
    fprintf(f, "max_drawdown,%.8f\n", stats->max_drawdown);
    fprintf(f, "calmar_ratio,%.8f\n", stats->calmar_ratio);
    fprintf(f, "start_time,%llu\n", (unsigned long long)stats->start_time);
    fprintf(f, "end_time,%llu\n", (unsigned long long)stats->end_time);
    fprintf(f, "num_trades,%zu\n", stats->num_trades);
    fprintf(f, "win_rate,%.8f\n", stats->win_rate);
    fprintf(f, "profit_factor,%.8f\n", stats->profit_factor);

    fclose(f);
    return 0;
}

int walk_forward_init(walk_forward_result_t *wf, size_t num_folds) {
    if (!wf || num_folds == 0) return -1;
    wf->curves = (equity_curve_t *)calloc(num_folds, sizeof(equity_curve_t));
    wf->stats = (backtest_stats_t *)calloc(num_folds, sizeof(backtest_stats_t));
    if (!wf->curves || !wf->stats) {
        free(wf->curves);
        free(wf->stats);
        return -1;
    }
    wf->num_folds = num_folds;
    return 0;
}

void walk_forward_free(walk_forward_result_t *wf) {
    if (!wf) return;
    for (size_t i = 0; i < wf->num_folds; i++) {
        equity_curve_free(&wf->curves[i]);
    }
    free(wf->curves);
    free(wf->stats);
    wf->curves = NULL;
    wf->stats = NULL;
    wf->num_folds = 0;
}

int walk_forward_add_fold(walk_forward_result_t *wf, const equity_curve_t *curve, const backtest_stats_t *stats) {
    if (!wf || !curve || !stats) return -1;
    for (size_t i = 0; i < wf->num_folds; i++) {
        if (wf->curves[i].count == 0) {
            if (equity_curve_init(&wf->curves[i], curve->count) != 0) return -1;
            memcpy(wf->curves[i].points, curve->points, curve->count * sizeof(equity_point_t));
            wf->curves[i].count = curve->count;
            wf->stats[i] = *stats;
            return 0;
        }
    }
    return -1;
}

int walk_forward_generate_summary_csv(const walk_forward_result_t *wf, const char *filename) {
    if (!wf || !filename) return -1;
    FILE *f = fopen(filename, "w");
    if (!f) return -1;

    fprintf(f, "fold,total_return,annualized_return,volatility,sharpe_ratio,sortino_ratio,max_drawdown,calmar_ratio\n");
    for (size_t i = 0; i < wf->num_folds; i++) {
        const backtest_stats_t *s = &wf->stats[i];
        fprintf(f, "%zu,%.8f,%.8f,%.8f,%.8f,%.8f,%.8f,%.8f\n",
                i, s->total_return, s->annualized_return, s->volatility,
                s->sharpe_ratio, s->sortino_ratio, s->max_drawdown, s->calmar_ratio);
    }

    double avg_sharpe = 0.0, avg_return = 0.0, avg_dd = 0.0;
    size_t valid = 0;
    for (size_t i = 0; i < wf->num_folds; i++) {
        if (wf->stats[i].volatility > 0) {
            avg_sharpe += wf->stats[i].sharpe_ratio;
            avg_return += wf->stats[i].annualized_return;
            avg_dd += wf->stats[i].max_drawdown;
            valid++;
        }
    }
    if (valid > 0) {
        fprintf(f, "AVERAGE,%.8f,%.8f,,%.8f,,%.8f,\n",
                avg_return / valid, avg_sharpe / valid, avg_dd / valid);
    }

    fclose(f);
    return 0;
}
