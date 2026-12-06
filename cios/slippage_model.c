/*
 * Copyright (c) 2023 Your Company Name. All rights reserved.
 *
 * This software is provided "as is" without warranty of any kind,
 * express or implied, including but not limited to the warranties
 * of merchantability, fitness for a particular purpose and
 * noninfringement. In no event shall the authors or copyright holders
 * be liable for any claim, damages or other liability, whether in an
 * action of contract, tort or otherwise, arising from, out of or in
 * connection with the software or the use or other dealings in the
 * software.
 */

#include <stdio.h>
#include <stdlib.h>
#include <math.h>

// Function to estimate slippage based on order size and recent volume
double estimate_slippage(double order_size, double recent_volume, const char* model) {
    if (model == NULL || strcmp(model, "paper") != 0) {
        return -1; // Unsupported model
    }

    // Simple linear model: slippage = (order_size / recent_volume) * 0.01
    double slippage = (order_size / recent_volume) * 0.01;
    return slippage;
}

int main() {
    double order_size = 1000.0;
    double recent_volume = 100000.0;
    const char* model = "paper";

    double slippage = estimate_slippage(order_size, recent_volume, model);
    if (slippage >= 0) {
        printf("Estimated slippage: %.2f%%\n", slippage);
    } else {
        printf("Unsupported model\n");
    }

    return 0;
}
