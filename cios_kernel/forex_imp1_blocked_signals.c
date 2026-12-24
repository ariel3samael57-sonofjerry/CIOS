#include <stdint.h>
#include <stddef.h>
#include <string.h>

typedef struct {
    char reason[64];
    char pair[16];
    int direction;
    int64_t timestamp;
    double shadow_pnl;
    int shadow_won;
} BlockedSignal;

typedef struct {
    BlockedSignal signals[256];
    size_t count;
} BlockedSignalLog;

void blocked_signal_log_init(BlockedSignalLog *log) {
    log->count = 0;
    memset(log->signals, 0, sizeof(log->signals));
}

int blocked_signal_log_add(BlockedSignalLog *log, const char *reason, const char *pair, int direction, int64_t timestamp, double shadow_pnl) {
    if (log->count >= 256) return -1;
    BlockedSignal *sig = &log->signals[log->count];
    strncpy(sig->reason, reason, 63);
    sig->reason[63] = '\0';
    strncpy(sig->pair, pair, 15);
    sig->pair[15] = '\0';
    sig->direction = direction;
    sig->timestamp = timestamp;
    sig->shadow_pnl = shadow_pnl;
    sig->shadow_won = (shadow_pnl > 0.0);
    log->count++;
    return 0;
}

typedef struct {
    int total_blocked;
    int would_win;
    int would_lose;
    double total_shadow_pnl;
} DisagreementReport;

void blocked_signal_generate_report(const BlockedSignalLog *log, DisagreementReport *report) {
    report->total_blocked = (int)log->count;
    report->would_win = 0;
    report->would_lose = 0;
    report->total_shadow_pnl = 0.0;

    for (size_t i = 0; i < log->count; i++) {
        const BlockedSignal *sig = &log->signals[i];
        if (sig->shadow_won) {
            report->would_win++;
        } else {
            report->would_lose++;
        }
        report->total_shadow_pnl += sig->shadow_pnl;
    }
}

int blocked_signal_verify_log(const BlockedSignalLog *log, const BlockedSignal *expected, size_t expected_count) {
    if (log->count != expected_count) return -1;
    for (size_t i = 0; i < expected_count; i++) {
        if (strcmp(log->signals[i].reason, expected[i].reason) != 0) return -1;
        if (strcmp(log->signals[i].pair, expected[i].pair) != 0) return -1;
        if (log->signals[i].direction != expected[i].direction) return -1;
        if (log->signals[i].timestamp != expected[i].timestamp) return -1;
        if (log->signals[i].shadow_pnl != expected[i].shadow_pnl) return -1;
        if (log->signals[i].shadow_won != expected[i].shadow_won) return -1;
    }
    return 0;
}

int blocked_signal_replay_session(const BlockedSignalLog *log, const BlockedSignal *manual_log, size_t manual_count, DisagreementReport *report) {
    if (blocked_signal_verify_log(log, manual_log, manual_count) != 0) {
        return -1;
    }
    blocked_signal_generate_report(log, report);
    return 0;
}

int blocked_signal_test(void) {
    BlockedSignalLog log;
    blocked_signal_log_init(&log);

    BlockedSignal expected[3];
    memset(expected, 0, sizeof(expected));

    strncpy(expected[0].reason, "same-direction-cap", 63);
    strncpy(expected[0].pair, "EURUSD", 15);
    expected[0].direction = 1;
    expected[0].timestamp = 1700000000;
    expected[0].shadow_pnl = 10.5;
    expected[0].shadow_won = 1;

    strncpy(expected[1].reason, "open-position", 63);
    strncpy(expected[1].pair, "GBPUSD", 15);
    expected[1].direction = -1;
    expected[1].timestamp = 1700000001;
    expected[1].shadow_pnl = -5.2;
    expected[1].shadow_won = 0;

    strncpy(expected[2].reason, "correlation-guard", 63);
    strncpy(expected[2].pair, "USDJPY", 15);
    expected[2].direction = 1;
    expected[2].timestamp = 1700000002;
    expected[2].shadow_pnl = 2.0;
    expected[2].shadow_won = 1;

    if (blocked_signal_log_add(&log, expected[0].reason, expected[0].pair, expected[0].direction, expected[0].timestamp, expected[0].shadow_pnl) != 0) return -1;
    if (blocked_signal_log_add(&log, expected[1].reason, expected[1].pair, expected[1].direction, expected[1].timestamp, expected[1].shadow_pnl) != 0) return -1;
    if (blocked_signal_log_add(&log, expected[2].reason, expected[2].pair, expected[2].direction, expected[2].timestamp, expected[2].shadow_pnl) != 0) return -1;

    DisagreementReport report;
    if (blocked_signal_replay_session(&log, expected, 3, &report) != 0) return -1;

    if (report.total_blocked != 3) return -1;
    if (report.would_win != 2) return -1;
    if (report.would_lose != 1) return -1;
    if (report.total_shadow_pnl < 7.299999 || report.total_shadow_pnl > 7.300001) return -1;

    return 0;
}
