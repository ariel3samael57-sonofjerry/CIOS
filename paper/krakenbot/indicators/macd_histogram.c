#include <stdint.h>
static int32_t macd_hist(int32_t fast, int32_t slow, int32_t signal) {
    int32_t macd = fast - slow;
    int32_t hist = macd - signal;
    return (hist > 0) ? 1 : ((hist < 0) ? -1 : 0);
}
