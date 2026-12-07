#include <stdbool.h>

/* paper-only krakenbot multi-timeframe confirmation */
bool multi_timeframe_confirm(int tf1, int tf2, int tf3) {
    return tf1 > 0 && tf2 > 0 && tf3 > 0;
}
