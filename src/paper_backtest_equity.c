/* Freestanding C11 - Paper backtest equity curve CSV export */

typedef unsigned long size_t;
typedef unsigned long long uint64_t;
typedef long long int64_t;

struct equity_point {
    uint64_t timestamp_sec;
    int64_t equity_cents;
    int64_t realized_pnl_cents;
};

static size_t format_i64(char *buf, int64_t val) {
    char tmp[24];
    size_t i = 0, written = 0;
    int neg = 0;
    uint64_t uval;

    if (val < 0) {
        neg = 1;
        uval = (uint64_t)(-val);
    } else {
        uval = (uint64_t)val;
    }
    do {
        tmp[i++] = (char)('0' + (uval % 10));
        uval /= 10;
    } while (uval > 0);
    if (neg) buf[written++] = '-';
    while (i > 0) buf[written++] = tmp[--i];
    return written;
}

size_t export_equity_curve_csv(const struct equity_point *pts, size_t count, char *out, size_t out_cap) {
    const char header[] = "timestamp_sec,equity_cents,realized_pnl_cents\n";
    size_t written = 0;
    for (size_t i = 0; header[i] != '\0'; ++i) {
        if (written + 1 >= out_cap) return written;
        out[written++] = header[i];
    }
    for (size_t i = 0; i < count; ++i) {
        if (written + 64 >= out_cap) break;
        written += format_i64(out + written, (int64_t)pts[i].timestamp_sec);
        out[written++] = ',';
        written += format_i64(out + written, pts[i].equity_cents);
        out[written++] = ',';
        written += format_i64(out + written, pts[i].realized_pnl_cents);
        out[written++] = '\n';
    }
    if (written < out_cap) out[written] = '\0';
    return written;
}
