#ifndef VOL_TARGET_H
#define VOL_TARGET_H

/* Compute exposure scaling factor to target a desired volatility.
 * Returns 0 if current_vol is non-positive.
 * The result is clamped to the range [0.1, 10.0] to avoid extreme leverage.
 */
double volatility_target_scale(double current_vol, double target_vol);

#endif /* VOL_TARGET_H */
