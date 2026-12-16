#include "evolve.h"

static float tune_op(uint8_t op, float rate) {
	if (op == OP_CROSS) return rate * 0.95f;
	if (op == OP_MUT) return rate * 1.05f;
	return rate;
}

void evolve_tune_genetic(struct pop *p) {
	p->cross_rate = tune_op(OP_CROSS, p->cross_rate);
}
