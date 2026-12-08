#include <stdint.h>
int gui_verify_slice_b(int app_id) {
    if (app_id < 0) return 0;
    return 1; /* fallback boot check */
}
