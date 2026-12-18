#include <stdint.h>
#include <limits.h>

// SPDX-License-Identifier: MIT
// Funding rate simulation for KrakenBot engine (paper only)
// No external dependencies, freestanding C11.

// Compute funding payment for a position over a time interval.
// position: signed position size in base units (e.g., contracts)
// funding_rate: signed rate per second, scaled by 1e9 (i.e., rate * 1e9)
// duration_seconds: elapsed time in seconds.
// Returns: signed funding payment in base currency units, scaled by 1e9.
// The calculation is: payment = position * funding_rate * duration_seconds / 1e9
// All intermediate results use 128-bit arithmetic to avoid overflow.
static inline __int128 mul128(__int128 a, __int128 b) { return a * b; }

int64_t simulate_funding(int64_t position, int64_t funding_rate, uint64_t duration_seconds) {
    __int128 prod = mul128((__int128)position, (__int128)funding_rate);
    prod = mul128(prod, (__int128)duration_seconds);
    __int128 result = prod / (int64_t)1000000000;
    if (result > INT64_MAX) return INT64_MAX;
    if (result < INT64_MIN) return INT64_MIN;
    return (int64_t)result;
}

