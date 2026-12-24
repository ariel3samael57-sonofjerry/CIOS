// Dynamic hedging strategy implementation
// Computes a hedge ratio based on market volatility.
// No external dependencies; suitable for freestanding environments.

// Clamp helper
static inline double clamp(double x, double lo, double hi) {
    return x < lo ? lo : (x > hi ? hi : x);
}

// Compute hedge ratio.
// price: current asset price (unused in simple model)
// vol: implied volatility (non‑negative)
// ttl: time to maturity in years (unused in simple model)
// Returns a ratio in [0,1].
double dynamic_hedge_ratio(double price, double vol, double ttl) {
    (void)price;
    (void)ttl;
    double ratio = 0.5;
    if (vol > 0.0) {
        ratio *= 1.0 / (1.0 + vol);
    }
    return clamp(ratio, 0.0, 1.0);
}
