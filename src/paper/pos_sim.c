#include <stdint.h>

enum slip_model { SLIP_FIXED, SLIP_LINEAR };
enum fee_model { FEE_FIXED, FEE_TIERED };

double apply_slip(double px, double sz, enum slip_model m) {
	if (m == SLIP_FIXED) return px * 0.0005;
	return px * sz * 0.0001;
}

double apply_fee(double notional, enum fee_model m) {
	if (m == FEE_FIXED) return notional * 0.0002;
	return notional * (notional > 10000 ? 0.0001 : 0.0003);
}
