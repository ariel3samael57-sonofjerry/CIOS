#include <stdbool.h>

bool kraken_ema_alignment(int tf1, int tf2, int tf3) {
    if (tf1 > 0 && tf2 > 0 && tf3 > 0) {
        if ((tf1 > tf2 && tf2 > tf3) || (tf1 < tf2 && tf2 < tf3)) {
            return true;
        }
    }
    return false;
}
