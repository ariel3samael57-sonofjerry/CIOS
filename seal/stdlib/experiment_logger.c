#include <stdint.h>

struct exp_logger {
    uint32_t level;
    void (*sink)(const char *);
};

static struct exp_logger cfg = {0, 0};

void exp_logger_configure(uint32_t lvl, void (*s)(const char *)) {
    cfg.level = lvl;
    cfg.sink = s;
}

void exp_logger_log(uint32_t lvl, const char *msg) {
    if (cfg.sink && lvl <= cfg.level)
        cfg.sink(msg);
}
#include <stdint.h>

void seal_log_experiment(const char *name, uint64_t value) {
    (void)name;
    (void)value;
    /* freestanding stub: write to kernel log ring */
}
