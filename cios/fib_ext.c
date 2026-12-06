#include <stdint.h>

typedef struct {
    double levels[5];
} FibExt;

void fib_ext_init(FibExt *f, double low, double high) {
    double range = high - low;
    f->levels[0] = high + 0.236 * range;
    f->levels[1] = high + 0.382 * range;
    f->levels[2] = high + 0.618 * range;
    f->levels[3] = high + 1.000 * range;
    f->levels[4] = high + 1.618 * range;
}

int fib_ext_check(const FibExt *f, double price) {
    for (int i = 0; i < 5; i++) {
        if (price >= f->levels[i]) {
            return i;
        }
    }
    return -1;
}

void fib_ext_report(const FibExt *f, double price, char *buf, int size) {
    int idx = fib_ext_check(f, price);
    if (idx >= 0) {
        int len = 0;
        const char *msg = "Fib extension hit: ";
        while (*msg && len < size - 1) buf[len++] = *msg++;
        char num[3] = { '0' + idx, '\0' };
        while (*num && len < size - 1) buf[len++] = *num++;
        buf[len] = '\0';
    } else {
        int len = 0;
        const char *msg = "No fib extension hit";
        while (*msg && len < size - 1) buf[len++] = *msg++;
        buf[len] = '\0';
    }
}
