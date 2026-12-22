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
#include <string.h>

// Function to calculate RSI
double calculate_rsi(double prices[], int period, int length) {
    double gains[period], losses[period];
    memset(gains, 0, sizeof(gains));
    memset(losses, 0, sizeof(losses));

    for (int i = 1; i <= period; i++) {
        if (prices[i] > prices[i - 1]) {
            gains[i - 1] = prices[i] - prices[i - 1];
        } else {
            losses[i - 1] = prices[i - 1] - prices[i];
        }
    }

    double avg_gain = 0, avg_loss = 0;
    for (int i = 0; i < period; i++) {
        avg_gain += gains[i];
        avg_loss += losses[i];
    }
    avg_gain /= period;
    avg_loss /= period;

    double rs = avg_gain / avg_loss;
    return 100 - (100 / (1 + rs));
}

// Function to detect RSI divergence
int detect_rsi_divergence(double prices[], int rsi_period, int signal_period, int length) {
    double rsi_values[length];
    for (int i = 0; i < length; i++) {
        rsi_values[i] = calculate_rsi(prices, rsi_period, i + 1);
    }

    // Simple moving average for signal line
    double signal_values[length];
    for (int i = 0; i < length; i++) {
        double sum = 0;
        for (int j = i - signal_period + 1; j <= i; j++) {
            sum += rsi_values[j];
        }
        signal_values[i] = sum / signal_period;
    }

    // Check for divergence
    for (int i = signal_period; i < length; i++) {
        if ((rsi_values[i] > signal_values[i] && rsi_values[i - 1] <= signal_values[i - 1]) ||
            (rsi_values[i] < signal_values[i] && rsi_values[i - 1] >= signal_values[i - 1])) {
            return i;
        }
    }

    return -1;
}
