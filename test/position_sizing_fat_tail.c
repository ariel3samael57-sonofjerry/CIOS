#include "cios.h"

static double mc_fat_tail(double mu, double sigma, int trials) {
    double sum = 0.0;
    for (int i = 0; i < trials; i++) {
        double z = cios_randn();
        if (cios_rand() < 0.01) z *= 4.0;
        double ret = mu + sigma * z;
        sum += ret > 0.0 ? ret : 0.0;
    }
    return sum / trials;
}

int main(void) {
    double pos = mc_fat_tail(0.0, 0.02, 10000);
    cios_log("paper fat-tail pos %.6f\n", pos);
    return 0;
}
