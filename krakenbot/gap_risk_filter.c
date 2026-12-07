#include <stdbool.h>

bool krakenbot_session_gap_risk(double gap, bool session_active) {
	if (!session_active) return false;
	return gap > 0.02;
}
