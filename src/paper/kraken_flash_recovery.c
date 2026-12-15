#include <stdint.h>

double kraken_flash_recovery_metric(double pre_price, double low_price, double post_price) {
    if (pre_price <= low_price) return 0.0;
    double drop = pre_price - low_price;
    double recover = post_price - low_price;
    if (recover < 0.0) recover = 0.0;
    if (recover > drop) recover = drop;
    return recover / drop;
}
