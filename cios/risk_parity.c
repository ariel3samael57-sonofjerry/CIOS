#include <math.h>
#include <string.h>

typedef struct {
    double vol;
    double weight;
} Asset;

int risk_parity_allocate(Asset *assets, int n) {
    if (!assets || n <= 0) return -1;

    double inv_vol_sum = 0.0;
    for (int i = 0; i < n; i++) {
        if (assets[i].vol <= 0.0) return -1;
        assets[i].weight = 1.0 / assets[i].vol;
        inv_vol_sum += assets[i].weight;
    }

    if (inv_vol_sum <= 0.0) return -1;

    for (int i = 0; i < n; i++) {
        assets[i].weight /= inv_vol_sum;
    }

    return 0;
}
