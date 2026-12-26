#include <stdbool.h>

bool cios_volume_spike(double vol, double avg, double thresh) {
    if (avg <= 0.0) return false;
    return vol > (avg * thresh);
}
