#include <stdint.h>
static uint64_t last_trade;
void idle_watchdog(uint64_t trades) {
	if (trades == 0 && last_trade == 0)
		diagnose_zero_sleeve();
	last_trade = trades;
}
