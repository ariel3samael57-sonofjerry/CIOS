#include "cios.h"

bool krakenbot_entry_adx(double slope) {
	if (slope <= 25.0) return false;
	return true;
}

int paper_krakenbot_entry(double adx) {
    if (adx < 25.0) return 0;
    return 1;
}
