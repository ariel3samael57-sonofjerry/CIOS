#include <stdint.h>
#include <stddef.h>
#include <stdbool.h>

#define KRAKEN_GAP_MAX_THRESHOLD_PCT 500
#define KRAKEN_GAP_TIME_THRESHOLD_SEC 3600

typedef struct {
    uint64_t timestamp;
    uint64_t open;
    uint64_t high;
    uint64_t low;
    uint64_t close;
    uint64_t volume;
} kraken_ohlcv_t;

typedef enum {
    KRAKEN_GAP_NONE = 0,
    KRAKEN_GAP_TIME = 1,
    KRAKEN_GAP_PRICE = 2,
    KRAKEN_GAP_VOLUME = 4,
    KRAKEN_GAP_MISSING = 8,
} kraken_gap_type_t;

typedef struct {
    kraken_gap_type_t type;
    uint64_t expected_timestamp;
    uint64_t actual_timestamp;
    uint64_t price_diff_pct;
    size_t index;
} kraken_gap_info_t;

static uint64_t kraken_pct_diff(uint64_t a, uint64_t b)
{
    if (a == 0 || b == 0)
        return 0;
    return (a > b) ? ((a - b) * 100 / b) : ((b - a) * 100 / a);
}

int kraken_detect_gaps(const kraken_ohlcv_t *data, size_t count,
                       uint64_t expected_interval_sec,
                       kraken_gap_info_t *gaps, size_t *gap_count)
{
    if (!data || count < 2 || !gaps || !gap_count)
        return -1;

    size_t found = 0;
    uint64_t expected_ts = data[0].timestamp;

    for (size_t i = 1; i < count && found < *gap_count; i++) {
        expected_ts += expected_interval_sec;
        uint64_t actual_ts = data[i].timestamp;

        if (actual_ts > expected_ts + KRAKEN_GAP_TIME_THRESHOLD_SEC) {
            gaps[found++] = (kraken_gap_info_t){
                .type = KRAKEN_GAP_TIME | KRAKEN_GAP_MISSING,
                .expected_timestamp = expected_ts,
                .actual_timestamp = actual_ts,
                .price_diff_pct = 0,
                .index = i
            };
            expected_ts = actual_ts;
            continue;
        }

        uint64_t pct = kraken_pct_diff(data[i-1].close, data[i].open);
        if (pct > KRAKEN_GAP_MAX_THRESHOLD_PCT) {
            gaps[found++] = (kraken_gap_info_t){
                .type = KRAKEN_GAP_PRICE,
                .expected_timestamp = expected_ts,
                .actual_timestamp = actual_ts,
                .price_diff_pct = pct,
                .index = i
            };
        }

        if (data[i].volume == 0 && data[i-1].volume > 0) {
            gaps[found++] = (kraken_gap_info_t){
                .type = KRAKEN_GAP_VOLUME,
                .expected_timestamp = expected_ts,
                .actual_timestamp = actual_ts,
                .price_diff_pct = 0,
                .index = i
            };
        }

        expected_ts = actual_ts;
    }

    *gap_count = found;
    return 0;
}

bool kraken_gap_is_significant(const kraken_gap_info_t *gap)
{
    return gap && (gap->type & (KRAKEN_GAP_PRICE | KRAKEN_GAP_TIME));
}
