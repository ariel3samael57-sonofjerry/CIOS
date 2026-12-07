/*
 * Copyright (c) 2023 Your Name <your.email@example.com>
 *
 * Permission to use, copy, modify, and distribute this software for any
 * purpose with or without fee is hereby granted, provided that the above
 * copyright notice and this permission notice appear in all copies.
 *
 * THE SOFTWARE IS PROVIDED "AS IS" AND THE AUTHOR DISCLAIMS ALL WARRANTIES
 * WITH REGARD TO THIS SOFTWARE INCLUDING ALL IMPLIED WARRANTIES OF
 * MERCHANTABILITY AND FITNESS. IN NO EVENT SHALL THE AUTHOR BE LIABLE FOR
 * ANY SPECIAL, DIRECT, INDIRECT, OR CONSEQUENTIAL DAMAGES OR ANY DAMAGES
 * WHATSOEVER RESULTING FROM LOSS OF USE, DATA OR PROFITS, WHETHER IN AN
 * ACTION OF CONTRACT, NEGLIGENCE OR OTHER TORTIOUS ACTION, ARISING OUT OF
 * OR IN CONNECTION WITH THE USE OR PERFORMANCE OF THIS SOFTWARE.
 */

#include <stdio.h>
#include <stdlib.h>
#include <math.h>

#define MAX_PARAMS 10

double ema(double alpha, double prev_ema, double value) {
    return alpha * value + (1 - alpha) * prev_ema;
}

double atr(double true_range[], int period, int i) {
    if (i == 0) return 0;
    return (true_range[i] + true_range[i-1] * (period - 1)) / period;
}

void walk_forward_search(double prices[], int n, double spreads[], int m, double alpha_grid[], int alpha_count, double atr_period[]) {
    for (int i = 0; i < alpha_count; ++i) {
        for (int j = 0; j < m; ++j) {
            double ema_value = ema(alpha_grid[i], 0, prices[0]);
            double atr_value = atr(spreads, atr_period[j], 0);
            // Perform backtesting logic here
        }
    }
}

int main() {
    double prices[] = {1.1, 1.2, 1.3, 1.4, 1.5};
    double spreads[] = {0.01, 0.02, 0.03, 0.04, 0.05};
    double alpha_grid[] = {0.1, 0.2, 0.3};
    double atr_period[] = {5, 10, 15};

    walk_forward_search(prices, 5, spreads, 5, alpha_grid, 3, atr_period);

    return 0;
}
