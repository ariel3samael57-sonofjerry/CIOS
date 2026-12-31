#include <stdint.h>
#include <stddef.h>
#include <stdbool.h>

#define MAX_PAIRS 32
#define MAX_SLEEVES 6
#define MAX_TRADES 1024
#define MAX_ALERTS 64
#define SYMBOL_LEN 16
#define SLEEVE_NAME_LEN 16

typedef enum {
    SLEEVE_SCALP = 0,
    SLEEVE_MAIN = 1,
    SLEEVE_SHADOW = 2,
    SLEEVE_SWING = 3,
    SLEEVE_ADVISORY = 4,
    SLEEVE_KRAKEN = 5
} sleeve_id_t;

typedef struct {
    char symbol[SYMBOL_LEN];
    int64_t qty;        /* base currency, scaled 1e8 */
    int64_t entry_px;   /* scaled 1e8 */
    int64_t unrealized; /* scaled 1e8 */
    bool executed;      /* false for shadow */
} position_t;

typedef struct {
    char symbol[SYMBOL_LEN];
    int64_t qty;        /* signed, scaled 1e8 */
    int64_t px;         /* scaled 1e8 */
    int64_t fee;        /* scaled 1e8, quote currency */
    uint64_t ts;        /* unix seconds */
    sleeve_id_t sleeve;
    bool is_buy;
} trade_t;

typedef struct {
    char pair[SYMBOL_LEN];
    int64_t net_exposure;     /* base currency, scaled 1e8 */
    int64_t total_pnl;        /* quote currency, scaled 1e8 */
    int64_t total_fees;       /* quote currency, scaled 1e8 */
    uint32_t trade_count_state;
    uint32_t trade_count_journal;
    uint32_t grading_age_sec; /* seconds since last grading update */
    bool mismatch_flag;
} reconciliation_t;

typedef struct {
    char msg[128];
    uint64_t ts;
} alert_t;

static const char *sleeve_names[MAX_SLEEVES] = {
    "scalp", "main", "shadow", "swing", "advisory", "kraken"
};

static position_t positions[MAX_SLEEVES][MAX_PAIRS];
static uint32_t position_counts[MAX_SLEEVES];
static trade_t trades[MAX_TRADES];
static uint32_t trade_count;
static reconciliation_t recons[MAX_PAIRS];
static uint32_t recon_count;
static alert_t alerts[MAX_ALERTS];
static uint32_t alert_count;

static int str_eq(const char *a, const char *b) {
    while (*a && *a == *b) { a++; b++; }
    return *a == *b;
}

static void str_copy(char *dst, const char *src, size_t n) {
    size_t i = 0;
    while (i + 1 < n && src[i]) { dst[i] = src[i]; i++; }
    dst[i] = 0;
}

static int find_pair_idx(const char *symbol) {
    for (uint32_t i = 0; i < recon_count; i++) {
        if (str_eq(recons[i].pair, symbol)) return (int)i;
    }
    if (recon_count < MAX_PAIRS) {
        str_copy(recons[recon_count].pair, symbol, SYMBOL_LEN);
        recons[recon_count].net_exposure = 0;
        recons[recon_count].total_pnl = 0;
        recons[recon_count].total_fees = 0;
        recons[recon_count].trade_count_state = 0;
        recons[recon_count].trade_count_journal = 0;
        recons[recon_count].grading_age_sec = 0;
        recons[recon_count].mismatch_flag = false;
        return (int)recon_count++;
    }
    return -1;
}

static void add_alert(const char *fmt, const char *pair, int64_t v1, int64_t v2) {
    if (alert_count >= MAX_ALERTS) return;
    char *p = alerts[alert_count].msg;
    const char *f = fmt;
    while (*f && p < alerts[alert_count].msg + 127) {
        if (*f == '%' && f[1] == 's') {
            const char *s = pair;
            while (*s && p < alerts[alert_count].msg + 127) *p++ = *s++;
            f += 2;
        } else if (*f == '%' && f[1] == 'l') {
                char buf[32];
                int i = 0;
                int64_t val = (f[2] == 'd') ? v1 : v2;
                bool neg = val < 0;
                if (neg) val = -val;
                do { buf[i++] = '0' + (val % 10); val /= 10; } while (val && i < 31);
                if (neg && i < 31) buf[i++] = '-';
                while (i-- > 0 && p < alerts[alert_count].msg + 127) *p++ = buf[i];
                f += 3;
        } else {
            *p++ = *f++;
        }
    }
    *p = 0;
    alerts[alert_count].ts = 0; /* would be set by caller */
    alert_count++;
}

void reconciler_load_positions(sleeve_id_t sleeve, const position_t *pos, uint32_t count) {
    if (sleeve >= MAX_SLEEVES) return;
    uint32_t n = count < MAX_PAIRS ? count : MAX_PAIRS;
    for (uint32_t i = 0; i < n; i++) {
        positions[sleeve][position_counts[sleeve]++] = pos[i];
    }
}

void reconciler_load_trades(const trade_t *trd, uint32_t count) {
    uint32_t n = (trade_count + count < MAX_TRADES) ? count : MAX_TRADES - trade_count;
    for (uint32_t i = 0; i < n; i++) {
        trades[trade_count++] = trd[i];
    }
}

void reconciler_set_grading_age(const char *pair, uint32_t age_sec) {
    int idx = find_pair_idx(pair);
    if (idx >= 0) recons[idx].grading_age_sec = age_sec;
}

void reconciler_run(uint64_t now_ts) {
    /* Reset reconciliation state */
    for (uint32_t i = 0; i < recon_count; i++) {
        recons[i].net_exposure = 0;
        recons[i].total_pnl = 0;
        recons[i].total_fees = 0;
        recons[i].trade_count_state = 0;
        recons[i].trade_count_journal = 0;
        recons[i].mismatch_flag = false;
    }
    alert_count = 0;

    /* Aggregate positions from all sleeves */
    for (sleeve_id_t s = 0; s < MAX_SLEEVES; s++) {
        for (uint32_t i = 0; i < position_counts[s]; i++) {
            position_t *p = &positions[s][i];
            int idx = find_pair_idx(p->symbol);
            if (idx < 0) continue;
            int64_t qty = p->qty;
            if (s == SLEEVE_SHADOW && !p->executed) {
                /* Shadow positions are hypothetical, track separately */
            }
            recons[idx].net_exposure += qty;
            recons[idx].trade_count_state++;
        }
    }

    /* Aggregate trades from journal */
    for (uint32_t i = 0; i < trade_count; i++) {
        trade_t *t = &trades[i];
        int idx = find_pair_idx(t->symbol);
        if (idx < 0) continue;
        recons[idx].trade_count_journal++;
        int64_t signed_qty = t->is_buy ? t->qty : -t->qty;
        recons[idx].net_exposure += signed_qty;
        recons[idx].total_fees += t->fee;
        /* Simplified P&L: would need mark price in real impl */
    }

    /* Detect mismatches */
    for (uint32_t i = 0; i < recon_count; i++) {
        reconciliation_t *r = &recons[i];
        if (r->trade_count_state != r->trade_count_journal) {
            r->mismatch_flag = true;
            add_alert("trade_count_mismatch pair=%s state=%ld journal=%ld",
                      r->pair, (long)r->trade_count_state, (long)r->trade_count_journal);
        }
        /* Check for NZD/USD specific case: main long vs shadow short */
        if (str_eq(r->pair, "NZD/USD") || str_eq(r->pair, "NZDUSD")) {
            int64_t main_qty = 0, shadow_qty = 0;
            for (uint32_t j = 0; j < position_counts[SLEEVE_MAIN]; j++) {
                if (str_eq(positions[SLEEVE_MAIN][j].symbol, r->pair))
                    main_qty += positions[SLEEVE_MAIN][j].qty;
            }
            for (uint32_t j = 0; j < position_counts[SLEEVE_SHADOW]; j++) {
                if (str_eq(positions[SLEEVE_SHADOW][j].symbol, r->pair))
                    shadow_qty += positions[SLEEVE_SHADOW][j].qty;
            }
            int64_t net = main_qty + shadow_qty;
            if (net != 0) {
                r->mismatch_flag = true;
                add_alert("net_exposure_mismatch pair=%s main=%ld shadow=%ld net=%ld",
                          r->pair, (long)main_qty, (long)shadow_qty, (long)net);
            }
        }
        /* Grading staleness */
        if (r->grading_age_sec > 3600) { /* > 1 hour */
            add_alert("grading_stale pair=%s age=%lds", r->pair, (long)r->grading_age_sec, 0);
        }
    }
}

uint32_t reconciler_get_alerts(alert_t *out, uint32_t max) {
    uint32_t n = alert_count < max ? alert_count : max;
    for (uint32_t i = 0; i < n; i++) out[i] = alerts[i];
    return n;
}

uint32_t reconciler_get_reconciliations(reconciliation_t *out, uint32_t max) {
    uint32_t n = recon_count < max ? recon_count : max;
    for (uint32_t i = 0; i < n; i++) out[i] = recons[i];
    return n;
}
