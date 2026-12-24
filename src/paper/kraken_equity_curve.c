/* Freestanding C11 - Paper Kraken Equity Curve Exporter */

typedef unsigned long long uint64_t;
typedef long long int64_t;
typedef unsigned int uint32_t;

struct equity_point {
    uint64_t timestamp_sec;
    int64_t balance_sats;
    int64_t unrealized_pnl_sats;
};

static uint32_t write_int64(char *buf, int64_t val) {
    char temp[32];
    uint32_t t_idx = 0;
    uint32_t out_idx = 0;
    uint64_t uval;

    if (val < 0) {
        buf[out_idx++] = '-';
        uval = (uint64_t)(-val);
    } else {
        uval = (uint64_t)val;
    }

    if (uval == 0) {
        temp[t_idx++] = '0';
    } else {
        while (uval > 0) {
            temp[t_idx++] = (char)('0' + (uval % 10));
            uval /= 10;
        }
    }
    while (t_idx > 0) {
        buf[out_idx++] = temp[--t_idx];
    }
    return out_idx;
}

uint32_t export_equity_curve_csv(const struct equity_point *points, uint32_t count, char *out_buf, uint32_t max_len) {
    static const char header[] = "timestamp,equity_sats\n";
    uint32_t pos = 0;
    while (header[pos] && pos < max_len) {
        out_buf[pos] = header[pos];
        pos++;
    }

    for (uint32_t i = 0; i < count; i++) {
        if (pos + 48 >= max_len) break;
        pos += write_int64(&out_buf[pos], (int64_t)points[i].timestamp_sec);
        if (pos < max_len) out_buf[pos++] = ',';

        int64_t total_equity = points[i].balance_sats + points[i].unrealized_pnl_sats;
        pos += write_int64(&out_buf[pos], total_equity);
        if (pos < max_len) out_buf[pos++] = '\n';
    }
    if (pos < max_len) out_buf[pos] = '\0';
    else if (max_len > 0) out_buf[max_len - 1] = '\0';
    return pos;
}
