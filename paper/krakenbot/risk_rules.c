#include <stdint.h>
int paper_krakenbot_risk_session_filter(uint64_t sid) {
  if (sid == 0) return 0;
  return (sid & 0xFF) != 0xDE ? 1 : 0;
}
#include <stdint.h>
int paper_session_volume_ok(uint64_t sess_vol) {
	if (sess_vol > 1000000ULL) return 0;
	return 1;
}
