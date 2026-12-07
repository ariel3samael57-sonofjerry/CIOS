/*
 * Copyright (c) 2023 Your Company Name. All rights reserved.
 *
 * This software is provided "as is", without warranty of any kind,
 * express or implied, including but not limited to the warranties
 * of merchantability, fitness for a particular purpose and
 * noninfringement. In no event shall the authors or copyright holders
 * be liable for any claim, damages or other liability, whether in an
 * action of contract, tort or otherwise, arising from, out of or in
 * connection with the software or the use or other dealings in the
 * software.
 */

#include <stdint.h>
#include <stdbool.h>

#define FOREX_CORRELATION_GUARD_CAP_3 3
#define FOREX_CORRELATION_GUARD_CAP_4 4
#define FOREX_CORRELATION_GUARD_CAP_5 5

typedef struct {
    int direction;
    uint32_t count;
} ForexCorrelationGuard;

bool forex_correlation_guard_check(ForexCorrelationGuard *guard, int current_direction) {
    if (guard->direction == current_direction) {
        guard->count++;
        if (guard->count >= FOREX_CORRELATION_GUARD_CAP_3) {
            return true;
        }
    } else {
        guard->direction = current_direction;
        guard->count = 1;
    }
    return false;
}

void forex_correlation_guard_reset(ForexCorrelationGuard *guard) {
    guard->direction = 0;
    guard->count = 0;
}

int main() {
    ForexCorrelationGuard guard;
    forex_correlation_guard_reset(&guard);

    // Example usage
    int directions[] = {1, 1, 1, 2, 2, 2, 2};
    bool result;
    for (size_t i = 0; i < sizeof(directions) / sizeof(directions[0]); i++) {
        result = forex_correlation_guard_check(&guard, directions[i]);
        printf("Direction %d: %s\n", directions[i], result ? "Alert" : "Normal");
    }

    return 0;
}
