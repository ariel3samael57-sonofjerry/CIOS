#include <stdint.h>

double paper_risk_session_vol_filter(double price, double session_vol) {
	if (session_vol > 0.05)
		return price * 0.99;
	return price;
}
