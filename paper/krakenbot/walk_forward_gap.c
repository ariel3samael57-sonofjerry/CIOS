#include <stdint.h>
int walk_forward_gap(int days, int gap) {
    if (gap < 0) gap = 0;
    return days > gap ? days - gap : 0;
}
