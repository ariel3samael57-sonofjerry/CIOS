#include "prune.h"

int correlation_decay_filter(double corr, double decay) {
	if (decay <= 0.0) return 0;
	return (corr * decay) > 0.5;
}
