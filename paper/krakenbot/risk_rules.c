#include <stdint.h>
int paper_session_volume_ok(uint64_t sess_vol) {
	if (sess_vol > 1000000ULL) return 0;
	return 1;
}
