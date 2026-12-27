#include <stdint.h>

typedef struct {
    uint32_t row_count;
    uint32_t bytes_per_row;
    uint32_t instruction_limit;
    uint32_t alarm_threshold_pct;
} otan_headroom_cfg_t;

typedef struct {
    uint32_t estimated_instructions;
    uint32_t limit;
    int alarm;
} otan_headroom_result_t;

otan_headroom_result_t otan_headroom_check(const otan_headroom_cfg_t *cfg) {
    otan_headroom_result_t res;
    res.limit = cfg->instruction_limit;
    res.estimated_instructions = cfg->row_count * cfg->bytes_per_row;
    res.alarm = 0;

    if (cfg->instruction_limit == 0) {
        res.alarm = 1;
        return res;
    }

    uint32_t threshold = (cfg->instruction_limit * cfg->alarm_threshold_pct) / 100;
    if (res.estimated_instructions > threshold) {
        res.alarm = 1;
    }
    return res;
}

int otan_headroom_test(void) {
    otan_headroom_cfg_t cfg = {
        .row_count = 100000,
        .bytes_per_row = 12,
        .instruction_limit = 1000000,
        .alarm_threshold_pct = 80
    };
    otan_headroom_result_t r = otan_headroom_check(&cfg);
    if (r.alarm != 1) return 1;
    if (r.estimated_instructions != 1200000) return 1;
    if (r.limit != 1000000) return 1;

    cfg.row_count = 1000;
    r = otan_headroom_check(&cfg);
    if (r.alarm != 0) return 1;
    return 0;
}
