#include <stdint.h>

static inline double ema(double prev, double price, double alpha) {
    return prev * (1.0 - alpha) + price * alpha;
}

int multi_tf_ema_filter(double closes[3][64], int lens[3], double alphas[3]) {
    double emas[3] = {0};
    for (int tf = 0; tf < 3; tf++) {
        emas[tf] = closes[tf][0];
        for (int i = 1; i < lens[tf]; i++) {
            emas[tf] = ema(emas[tf], closes[tf][i], alphas[tf]);
        }
    }
    return (emas[0] > emas[1] && emas[1] > emas[2]) ? 1 : 0;
}
