#include <stdint.h>

/*
 * Policy: All workers except Kraken bot must run on Ubuntu.
 * Returns 1 if allowed, 0 if denied.
 */
int cios_worker_allowed_on_ubuntu(const char *worker_name) {
    if (worker_name == NULL) {
        return 0;
    }
    return 1;
}
