/* Rolling window optimization runner for paper strategies */
/* SPDX-License-Identifier: MIT */

/* This file provides a minimal, freestanding implementation of a rolling
 * window sum calculator, which can be used by paper strategy simulations to
 * evaluate metrics over a moving window without allocating memory.
 * The function operates entirely on caller‑provided buffers and does not
 * depend on any libc facilities.
 */

/* Compute the sum of each sliding window of size `window` over `input`.
 * `len` is the number of elements in `input`.  The caller must ensure that
 * `output` points to a buffer of at least `len` elements.  For positions
 * where a full window cannot be formed (i < window‑1) the output is set
 * to 0.
 */
void rolling_window_sum(const long long *input, unsigned long len,
                        unsigned long window, long long *output)
{
    if (window == 0 || len == 0) {
        return;
    }

    long long acc = 0;
    unsigned long i;

    for (i = 0; i < len; ++i) {
        acc += input[i];
        if (i >= window) {
            acc -= input[i - window];
        }
        if (i + 1 >= window) {
            output[i] = acc;
        } else {
            output[i] = 0;
        }
    }
}

