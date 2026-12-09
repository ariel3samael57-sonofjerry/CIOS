#include <stdint.h>

int filter_strategy_by_session_time(uint64_t session_start, uint64_t candidate_ts, uint64_t window) {
    if (candidate_ts < session_start) return 0;
    if (candidate_ts > session_start + window) return 0;
    return 1;
}
