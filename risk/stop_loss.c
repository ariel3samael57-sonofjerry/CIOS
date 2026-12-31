/* Adaptive stop-loss implementation using ATR multiples.
 * Paper/testnet only. No external dependencies, freestanding C11.
 */

/* Compute stop-loss price given entry price, ATR value, and multiplier.
 * Returns the price level at which a stop-loss order should be placed.
 */
static inline float adaptive_stop_loss(float entry_price,
                                        float atr,
                                        float atr_multiplier)
{
    return entry_price - (atr * atr_multiplier);
}

/* Example usage (not compiled in production):
 * float sl = adaptive_stop_loss(100.0f, 2.5f, 1.5f); // => 96.25f
 */

