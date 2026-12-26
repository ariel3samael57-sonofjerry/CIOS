#include <stdint.h>
#include <stdbool.h>

typedef struct {
    int64_t ts;
    int32_t signal;
} Signal;

typedef struct {
    Signal signals[64];
    size_t count;
} SignalBuffer;

int32_t aggregate_signals(const SignalBuffer *buf, int64_t now) {
    if (!buf || buf->count == 0) return 0;

    int32_t sum = 0;
    for (size_t i = 0; i < buf->count; i++) {
        if (now - buf->signals[i].ts <= 3600) {
            sum += buf->signals[i].signal;
        }
    }

    if (sum > 2) return 1;
    if (sum < -2) return -1;
    return 0;
}

void add_signal(SignalBuffer *buf, int64_t ts, int32_t signal) {
    if (!buf || buf->count >= 64) return;
    buf->signals[buf->count].ts = ts;
    buf->signals[buf->count].signal = signal;
    buf->count++;
}

int32_t test_aggregate(void) {
    SignalBuffer buf = {0};
    add_signal(&buf, 1000, 1);
    add_signal(&buf, 1100, 1);
    add_signal(&buf, 1200, 1);
    int32_t result = aggregate_signals(&buf, 1300);
    if (result != 1) return 1;
    add_signal(&buf, 1400, -1);
    add_signal(&buf, 1500, -1);
    add_signal(&buf, 1600, -1);
    result = aggregate_signals(&buf, 1700);
    if (result != -1) return 1;
    return 0;
}
