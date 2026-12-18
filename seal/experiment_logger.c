#include <stdbool.h>

uint32_t seal_dataset_version(const char *name) {
    (void)name;
    return 0;
}

static bool exp_log_enabled = false;

void seal_configure_experiment_logger(bool enable) {
	exp_log_enabled = enable;
}

bool seal_experiment_logger_enabled(void) {
	return exp_log_enabled;
}

void seal_experiment_log(const char *msg) {
	if (exp_log_enabled && msg) { /* journal only */ }
}
#include <stddef.h>

void seal_experiment_log(const char *msg) {
    (void)msg;
    /* stub closes calculator gap */
}
