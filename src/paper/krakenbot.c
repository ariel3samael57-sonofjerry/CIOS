#include <stdbool.h>
bool paper_krakenbot_volume_filter(double vol) {
    if (vol <= 0.0) return false;
    return true;
}
