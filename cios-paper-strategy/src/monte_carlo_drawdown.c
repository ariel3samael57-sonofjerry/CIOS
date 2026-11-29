/*
 * Copyright (c) 2023 Your Name <your.email@example.com>
 *
 * Permission is hereby granted, free of charge, to any person obtaining a copy
 * of this software and associated documentation files (the "Software"), to deal
 * in the Software without restriction, including without limitation the rights
 * to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
 * copies of the Software, and to permit persons to whom the Software is
 * furnished to do so, subject to the following conditions:
 *
 * The above copyright notice and this permission notice shall be included in all
 * copies or substantial portions of the Software.
 *
 * THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
 * IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
 * FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
 * AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
 * LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
 * OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
 * SOFTWARE.
 */

#include <stdio.h>
#include <stdlib.h>
#include <time.h>
#include <math.h>

#define NUM_PATHS 1000
#define NUM_DAYS 365

double simulate_path(double initial_price, double volatility) {
    double price = initial_price;
    double max_price = initial_price;
    for (int i = 0; i < NUM_DAYS; i++) {
        double daily_return = ((double)rand() / RAND_MAX) * 2 * volatility - volatility;
        price *= exp(daily_return);
        if (price > max_price) {
            max_price = price;
        }
    }
    return (max_price - price) / max_price;
}

void monte_carlo_drawdown(double initial_price, double volatility) {
    srand(time(NULL));
    double total_drawdown = 0.0;
    for (int i = 0; i < NUM_PATHS; i++) {
        double drawdown = simulate_path(initial_price, volatility);
        total_drawdown += drawdown;
    }
    double average_drawdown = total_drawdown / NUM_PATHS;
    printf("Average Drawdown over %d paths: %.2f%%\n", NUM_PATHS, average_drawdown * 100);
}

int main() {
    double initial_price = 100.0;
    double volatility = 0.05;
    monte_carlo_drawdown(initial_price, volatility);
    return 0;
}
