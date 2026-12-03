#include <stdint.h>

typedef struct {
    float price;
    float rsi;
} rsi_point_t;

int rsi_divergence_detect(const rsi_point_t *series, int len, int *div_type) {
    if (!series || len < 4 || !div_type) return 0;

    int i = len - 1;
    int j = len - 2;

    while (j > 0) {
        if (series[i].price > series[j].price && series[i].rsi < series[j].rsi) {
            *div_type = 1;
            return 1;
        }
        if (series[i].price < series[j].price && series[i].rsi > series[j].rsi) {
            *div_type = -1;
            return 1;
        }
        j--;
    }

    return 0;
}
