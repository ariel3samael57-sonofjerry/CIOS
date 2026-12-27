/* SPDX-License-Identifier: MIT */
/* 
 * R9 Forex Floor Violation Decision Rule
 * Implements the self‑audit check for rule R9‑forex‑floor‑violated.
 * Returns 1 if the current price breaches the floor threshold,
 * otherwise returns 0.
 *
 * This file is freestanding C11 and does not depend on any libc
 * facilities. It can be compiled for x86_64, aarch64, or riscv64.
 */

/* 
 * Evaluate whether a forex price violates the floor.
 * Parameters:
 *   price - current market price (scaled integer, e.g., cents)
 *   floor - floor price threshold (same scaling as price)
 * Returns:
 *   1 if price < floor (violation), 0 otherwise.
 */
static inline int r9_forex_floor_violated(int price, int floor)
{
    return (price < floor) ? 1 : 0;
}

/* Exported symbol for external linkage */
int r9_forex_floor_violated_export(int price, int floor)
{
    return r9_forex_floor_violated(price, floor);
}
/* End of r9_forex_floor.c */
