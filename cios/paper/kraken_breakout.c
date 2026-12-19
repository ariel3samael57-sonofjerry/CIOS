#include <stdint.h>
#include <stddef.h>

typedef struct {
    double high;
    double low;
    double close;
} Bar;

typedef struct {
    double entry;
    double stop;
    double target;
    int active;
} Position;

typedef struct {
    double equity;
    double peak;
    int trades;
    int wins;
} BacktestResult;

static int is_breakout(const Bar *bars, size_t n, size_t i, int lookback) {
    if (i < (size_t)lookback) return 0;
    double max_high = 0.0;
    for (int j = 1; j <= lookback; j++) {
        if (bars[i - j].high > max_high) max_high = bars[i - j].high;
    }
    return bars[i].close > max_high;
}

static int is_breakdown(const Bar *bars, size_t n, size_t i, int lookback) {
    if (i < (size_t)lookback) return 0;
    double min_low = bars[i - 1].low;
    for (int j = 2; j <= lookback; j++) {
        if (bars[i - j].low < min_low) min_low = bars[i - j].low;
    }
    return bars[i].close < min_low;
}

static void update_position(Position *pos, const Bar *bar, BacktestResult *res) {
    if (!pos->active) return;

    if (bar->low <= pos->stop) {
        res->equity -= (pos->entry - pos->stop);
        res->trades++;
        pos->active = 0;
    } else if (bar->high >= pos->target) {
        res->equity += (pos->target - pos->entry);
        res->trades++;
        res->wins++;
        pos->active = 0;
    }
}

static void open_position(Position *pos, const Bar *bar, int direction) {
    pos->entry = bar->close;
    pos->active = 1;
    if (direction > 0) {
        pos->stop = bar->low;
        pos->target = bar->close + (bar->high - bar->low) * 1.5;
    } else {
        pos->stop = bar->high;
        pos->target = bar->close - (bar->high - bar->low) * 1.5;
    }
}

BacktestResult run_breakout_backtest(const Bar *bars, size_t n, int lookback) {
    BacktestResult res = {1000.0, 1000.0, 0, 0};
    Position pos = {0.0, 0.0, 0.0, 0};

    for (size_t i = 0; i < n; i++) {
        update_position(&pos, &bars[i], &res);

        if (!pos.active) {
            if (is_breakout(bars, n, i, lookback)) {
                open_position(&pos, &bars[i], 1);
            } else if (is_breakdown(bars, n, i, lookback)) {
                open_position(&pos, &bars[i], -1);
            }
        }

        if (res.equity > res.peak) res.peak = res.equity;
    }

    if (pos.active) {
        res.equity += (bars[n-1].close - pos.entry) * (pos.target > pos.entry ? 1 : -1);
        res.trades++;
    }

    return res;
}

int main(void) {
    Bar bars[] = {
        {102.0, 98.0, 100.0},
        {103.0, 99.0, 101.0},
        {104.0, 100.0, 102.0},
        {105.0, 101.0, 103.0},
        {106.0, 102.0, 104.0},
        {107.0, 103.0, 105.0},
        {108.0, 104.0, 106.0},
        {109.0, 105.0, 107.0},
        {110.0, 106.0, 108.0},
        {111.0, 107.0, 109.0},
    };

    BacktestResult r = run_breakout_backtest(bars, sizeof(bars)/sizeof(bars[0]), 3);

    if (r.trades == 0) return 1;
    if (r.equity <= 1000.0) return 1;

    Bar downtrend[] = {
        {110.0, 106.0, 108.0},
        {109.0, 105.0, 107.0},
        {108.0, 104.0, 106.0},
        {107.0, 103.0, 105.0},
        {106.0, 102.0, 104.0},
        {105.0, 101.0, 103.0},
        {104.0, 100.0, 102.0},
        {103.0, 99.0, 101.0},
        {102.0, 98.0, 100.0},
        {101.0, 97.0, 99.0},
    };

    BacktestResult r2 = run_breakout_backtest(downtrend, sizeof(downtrend)/sizeof(downtrend[0]), 3);
    if (r2.trades == 0) return 1;

    Bar flat[] = {
        {101.0, 99.0, 100.0},
        {101.0, 99.0, 100.0},
        {101.0, 99.0, 100.0},
        {101.0, 99.0, 100.0},
        {101.0, 99.0, 100.0},
    };

    BacktestResult r3 = run_breakout_backtest(flat, sizeof(flat)/sizeof(flat[0]), 3);
    if (r3.trades != 0) return 1;

    return 0;
}
