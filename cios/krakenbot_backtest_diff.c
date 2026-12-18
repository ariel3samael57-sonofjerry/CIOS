#include <stdio.h>
#include <string.h>
#include <math.h>

typedef struct {
    double initial_balance;
    double final_balance;
    double total_trades;
    double win_rate;
    double max_drawdown;
    double sharpe_ratio;
} BacktestResult;

typedef struct {
    const char *name;
    BacktestResult result;
} StrategyResult;

static void print_header(const char *title) {
    printf("=== %s ===\n", title);
    printf("%-20s %15s %15s %15s %15s %15s %15s\n",
           "Strategy", "Initial", "Final", "Trades", "Win Rate", "Max DD", "Sharpe");
    printf("--------------------------------------------------------------------------------------------\n");
}

static void print_result(const StrategyResult *sr) {
    printf("%-20s %15.2f %15.2f %15.0f %14.2f%% %14.2f%% %15.2f\n",
           sr->name,
           sr->result.initial_balance,
           sr->result.final_balance,
           sr->result.total_trades,
           sr->result.win_rate * 100.0,
           sr->result.max_drawdown * 100.0,
           sr->result.sharpe_ratio);
}

static void print_diff(const StrategyResult *base, const StrategyResult *comp) {
    double diff_final = comp->result.final_balance - base->result.final_balance;
    double diff_win = (comp->result.win_rate - base->result.win_rate) * 100.0;
    double diff_dd = (comp->result.max_drawdown - base->result.max_drawdown) * 100.0;
    double diff_sharpe = comp->result.sharpe_ratio - base->result.sharpe_ratio;

    printf("\n--- Diff: %s vs %s ---\n", comp->name, base->name);
    printf("Final Balance Delta: %+.2f\n", diff_final);
    printf("Win Rate Delta:      %+.2f%%\n", diff_win);
    printf("Max Drawdown Delta:  %+.2f%%\n", diff_dd);
    printf("Sharpe Ratio Delta:  %+.2f\n", diff_sharpe);
}

int main(void) {
    StrategyResult strategies[] = {
        {
            .name = "Baseline",
            .result = {
                .initial_balance = 10000.0,
                .final_balance = 10500.0,
                .total_trades = 150,
                .win_rate = 0.52,
                .max_drawdown = 0.08,
                .sharpe_ratio = 1.2
            }
        },
        {
            .name = "Optimized",
            .result = {
                .initial_balance = 10000.0,
                .final_balance = 11200.0,
                .total_trades = 145,
                .win_rate = 0.58,
                .max_drawdown = 0.06,
                .sharpe_ratio = 1.8
            }
        },
        {
            .name = "Aggressive",
            .result = {
                .initial_balance = 10000.0,
                .final_balance = 10100.0,
                .total_trades = 200,
                .win_rate = 0.45,
                .max_drawdown = 0.15,
                .sharpe_ratio = 0.8
            }
        }
    };

    size_t n = sizeof(strategies) / sizeof(strategies[0]);

    print_header("Krakenbot Backtest Results (Paper Only)");
    for (size_t i = 0; i < n; i++) {
        print_result(&strategies[i]);
    }

    if (n > 1) {
        print_diff(&strategies[0], &strategies[1]);
    }
    if (n > 2) {
        print_diff(&strategies[0], &strategies[2]);
    }

    return 0;
}
