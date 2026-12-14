#include "skynet.h"

void skynet_log_experiment_meta(const char *id, const char *model, int tokens) {
    if (!id || !model) return;
    skynet_write_meta("exp", id);
    skynet_write_meta("model", model);
    skynet_write_meta_int("tokens", tokens);
    skynet_flush_meta();
}
