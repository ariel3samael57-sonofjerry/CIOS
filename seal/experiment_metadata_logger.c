#include <stddef.h>

struct exp_meta {
    const char *name;
    int enabled;
};

static struct exp_meta cfg = {0};

void seal_meta_logger_configure(const char *name, int enabled) {
    cfg.name = name;
    cfg.enabled = enabled;
}

void seal_meta_logger_log(const char *data) {
    if (cfg.enabled && cfg.name && data) {
        /* log to host */
    }
}
