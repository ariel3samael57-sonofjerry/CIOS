#include <stdbool.h>
static double sar_trail(double price, double prev_sar, double accel, double max_accel, bool is_long) {
    double sar = prev_sar;
    if (is_long) {
        if (price > sar) sar = prev_sar + accel * (price - prev_sar);
        if (sar > price) sar = price;
        if (accel < max_accel) accel += 0.02;
    } else {
        if (price < sar) sar = prev_sar + accel * (prev_sar - price);
        if (sar < price) sar = price;
        if (accel < max_accel) accel += 0.02;
    }
    return sar;
}
