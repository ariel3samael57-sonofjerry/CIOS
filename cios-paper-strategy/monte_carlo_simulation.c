/*
 * Copyright (c) 2023 Your Company Name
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

#define NUM_SIMULATIONS 10000
#define POSITION_SIZE 1000

double simulate_market_movement(double initial_price, double volatility, int days) {
    double price = initial_price;
    for (int i = 0; i < days; i++) {
        double daily_return = normal_distribution(0, volatility);
        price *= (1 + daily_return);
    }
    return price;
}

double normal_distribution(double mean, double stddev) {
    static double n2 = 0.0;
    static int n2_available = 0;
    if (!n2_available) {
        double x, y, r;
        do {
            x = 2.0 * rand() / RAND_MAX - 1;
            y = 2.0 * rand() / RAND_MAX - 1;
            r = x * x + y * y;
        } while (r == 0.0 || r > 1.0);
        double s = sqrt(-2.0 * log(r));
        double box_muller_y = x * s;
        n2 = y * s;
        n2_available = 1;
        return mean + stddev * box_muller_y;
    } else {
        n2_available = 0;
        return mean + stddev * n2;
    }
}

void monte_carlo_position_sizing(double initial_price, double volatility, int days) {
    srand(time(NULL));
    double total_profit = 0.0;
    for (int i = 0; i < NUM_SIMULATIONS; i++) {
        double final_price = simulate_market_movement(initial_price, volatility, days);
        double profit = final_price - initial_price;
        total_profit += profit;
    }
    printf("Average Profit per Simulation: %f\n", total_profit / NUM_SIMULATIONS);
}
