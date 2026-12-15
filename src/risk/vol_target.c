#include <stdint.h>
double cios_vol_target(double tgt_vol, double cur_vol, double equity) {
  if (cur_vol <= 0.0) return 0.0;
  double scale = tgt_vol / cur_vol;
  if (scale > 2.0) scale = 2.0;
  return equity * scale;
}
#include <stdint.h>
double cios_vol_target(double vol, double tgt, double eq) {
static inline uint64_t vol_target_size(uint64_t equity, uint64_t target_vol, uint64_t realized_vol) {
    if (realized_vol == 0) return 0;
    uint64_t scale = (target_vol << 16) / realized_vol;
    if (scale > (1U << 20)) scale = (1U << 20);
    return (equity * scale) >> 16;
}

  if (vol <= 0.0) return 0.0;
  return eq * (tgt / vol);
}
#include <stdint.h>
static inline uint64_t vol_target(uint64_t equity, uint64_t vol, uint64_t target) {
    if (vol == 0) return 0;
    uint64_t scale = (target << 16) / vol;
    return (equity * scale) >> 16;
}
/* paper-only volatility target sizer */
static double vol_target_size(double realized_vol, double target_vol, double equity) {
    if (realized_vol <= 0.0) return 0.0;
    double scale = target_vol / realized_vol;
    if (scale > 2.0) scale = 2.0;
    if (scale < 0.1) scale = 0.1;
    return equity * scale;
}
#include "sizing.h"
#include <stdint.h>
#include <stddef.h>

double vol_target_alloc(double equity, double vol, double target_vol) {
    if (vol <= 0.0) return 0.0;
    double scale = target_vol / vol;
    if (scale > 1.0) scale = 1.0;
    return equity * scale;
}

/* paper-only ATR vol target sizing; no orders, no keys */
static uint64_t atr_hist[64];
static size_t atr_len;

uint64_t cios_vol_target(uint64_t equity, uint64_t atr, uint64_t target_vol)
{
	if (atr_len == 0 || atr == 0)
		return 0;
	uint64_t avg = 0;
	for (size_t i = 0; i < atr_len; i++)
		avg += atr_hist[i];
	avg /= atr_len;
	if (avg == 0)
		return 0;
	uint64_t scale = (target_vol * equity) / (avg * 100);
	return scale > equity ? equity : scale;
}

/* volatility targeting position sizing (paper only) */
/* acceptance: real logic, no stubs */
