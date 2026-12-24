#include <stdint.h>
#include <stdbool.h>

typedef struct {
    double adx;
    double spread;
    double expectancy;
    double profit_factor;
    int trades;
    bool gate_passed;
} SleeveState;

typedef struct {
    double price;
    double high;
    double low;
    double adx;
    double spread;
} MarketData;

typedef struct {
    double entry;
    double stop;
    double size;
    bool active;
} Position;

static bool is_range_regime(const MarketData *md) {
    if (md == NULL) return false;
    return md->adx < 25.0;
}

static bool gate_check(const SleeveState *s) {
    if (s == NULL) return false;
    if (s->trades < 50) return false;
    if (s->expectancy <= 0.0) return false;
    if (s->profit_factor < 1.3) return false;
    return true;
}

static void update_state(SleeveState *s, double pnl, double spread) {
    if (s == NULL) return;
    s->trades++;
    s->expectancy += (pnl - s->expectancy) / (double)s->trades;
    if (pnl > 0.0) {
        s->profit_factor += pnl / spread;
    } else {
        s->profit_factor += pnl / spread;
    }
    s->gate_passed = gate_check(s);
}

static bool should_enter(const MarketData *md, const SleeveState *s) {
    if (md == NULL || s == NULL) return false;
    if (!is_range_regime(md)) return false;
    if (s->gate_passed) return true;
    if (s->trades < 50) return true;
    return false;
}

static double calc_stop(const MarketData *md, double entry) {
    if (md == NULL) return 0.0;
    double range = md->high - md->low;
    if (range <= 0.0) range = md->spread * 2.0;
    return entry - range * 0.5;
}

static double calc_size(const MarketData *md, double stop, double entry) {
    if (md == NULL) return 0.0;
    double risk = entry - stop;
    if (risk <= 0.0) return 0.0;
    double max_risk = 0.01;
    return max_risk / risk;
}

static void on_trade_close(SleeveState *s, Position *pos, double exit_price, double spread) {
    if (s == NULL || pos == NULL) return;
    double pnl = (exit_price - pos->entry) * pos->size;
    update_state(s, pnl, spread);
    pos->active = false;
}

static void on_trade_open(SleeveState *s, Position *pos, const MarketData *md) {
    if (s == NULL || pos == NULL || md == NULL) return;
    if (!should_enter(md, s)) return;
    pos->entry = md->price;
    pos->stop = calc_stop(md, pos->entry);
    pos->size = calc_size(md, pos->stop, pos->entry);
    pos->active = true;
}

static bool check_stop(const Position *pos, const MarketData *md) {
    if (pos == NULL || md == NULL) return false;
    if (!pos->active) return false;
    return md->price <= pos->stop;
}

static void process_tick(SleeveState *s, Position *pos, const MarketData *md) {
    if (s == NULL || pos == NULL || md == NULL) return;
    if (pos->active) {
        if (check_stop(pos, md)) {
            on_trade_close(s, pos, pos->stop, md->spread);
        }
    } else {
        on_trade_open(s, pos, md);
    }
}

static bool is_frozen(const SleeveState *s) {
    if (s == NULL) return false;
    return s->trades >= 50 && !s->gate_passed;
}

static void flag_for_parking(SleeveState *s) {
    if (s == NULL) return;
    if (is_frozen(s)) {
        s->gate_passed = false;
    }
}

static void init_state(SleeveState *s) {
    if (s == NULL) return;
    s->adx = 0.0;
    s->spread = 0.0;
    s->expectancy = 0.0;
    s->profit_factor = 0.0;
    s->trades = 0;
    s->gate_passed = false;
}

static void init_position(Position *pos) {
    if (pos == NULL) return;
    pos->entry = 0.0;
    pos->stop = 0.0;
    pos->size = 0.0;
    pos->active = false;
}

static void run_sleeve(SleeveState *s, Position *pos, const MarketData *md) {
    if (s == NULL || pos == NULL || md == NULL) return;
    process_tick(s, pos, md);
    flag_for_parking(s);
}

static bool sleeve_ready(const SleeveState *s) {
    if (s == NULL) return false;
    return s->gate_passed || s->trades < 50;
}

static void reset_sleeve(SleeveState *s, Position *pos) {
    init_state(s);
    init_position(pos);
}
