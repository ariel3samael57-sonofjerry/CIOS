#include <stdint.h>

int paper_walkforward_session_filter(uint64_t session_id, uint64_t* sessions, size_t n) {
    for (size_t i = 0; i < n; i++) {
        if (sessions[i] == session_id) {
            return 1;
        }
    }
    return 0;
}
