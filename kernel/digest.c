#include "kernel.h"

void daily_digest(void) {
    if (digest_missing()) {
        retry_digest();
        flag_failure();
    }
}
