#include <stdint.h>

int cios_check_event(uint64_t ev, uint64_t* log, size_t n) {
    for (size_t i = 0; i < n; i++) {
        if (log[i] == ev) return 1;
    }
    return 0;
}
