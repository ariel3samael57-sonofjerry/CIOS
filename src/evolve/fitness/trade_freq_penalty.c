#include "fitness.h"

double trade_freq_penalty(int trades, int limit) {
	if (trades <= limit) return 0.0;
	return (trades - limit) * 0.05;
}
