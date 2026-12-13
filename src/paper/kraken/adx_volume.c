#include <stdbool.h>

bool kraken_adx_volume_filter(double adx, double volume, double adx_th, double vol_th) {
    if (adx <= 0.0 || volume <= 0.0 || adx_th <= 0.0 || vol_th <= 0.0)
        return false;
    return adx > adx_th && volume > vol_th;
}
