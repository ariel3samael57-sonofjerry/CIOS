#include <stdint.h>
#include <stdbool.h>

typedef struct {
    int64_t ts;
    int8_t signal;
} Signal;

int8_t mtf_aggregate(const Signal *daily, const Signal *hourly, int64_t now) {
    if (!daily || !hourly) return 0;

    int64_t d_age = now - daily->ts;
    int64_t h_age = now - hourly->ts;

    if (d_age < 0 || h_age < 0) return 0;

    bool d_valid = (d_age < 86400);
    bool h_valid = (h_age < 3600);

    if (!d_valid && !h_valid) return 0;

    int8_t d_sig = d_valid ? daily->signal : 0;
    int8_t h_sig = h_valid ? hourly->signal : 0;

    if (d_sig == 1 && h_sig == 1) return 1;
    if (d_sig == -1 && h_sig == -1) return -1;

    if (d_sig != 0) return d_sig;
    if (h_sig != 0) return h_sig;

    return 0;
}

int8_t mtf_aggregate_test(void) {
    Signal d = {100, 1};
    Signal h = {100, 1};
    if (mtf_aggregate(&d, &h, 100) != 1) return -1;

    d.signal = 1;
    h.signal = -1;
    if (mtf_aggregate(&d, &h, 100) != 1) return -1;

    d.signal = 0;
    h.signal = -1;
    if (mtf_aggregate(&d, &h, 100) != -1) return -1;

    return 0;
}
