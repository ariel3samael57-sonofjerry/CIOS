/*
 * Copyright (c) 2023 Your Company Name. All rights reserved.
 *
 * This software is provided "as is", without warranty of any kind, express or
 * implied, including but not limited to the warranties of merchantability,
 * fitness for a particular purpose and noninfringement. In no event shall the
 * authors or copyright holders be liable for any claim, damages or other
 * liability, whether in an action of contract, tort or otherwise, arising from,
 * out of or in connection with the software or the use or other dealings in the
 * software.
 */

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>

#define MAX_SLIPPAGE_PARAMS 10

typedef struct {
    double base;
    double quote;
} SlippageParams;

SlippageParams slippage_params[MAX_SLIPPAGE_PARAMS];
int num_slippage_params = 0;

void add_slippage_param(double base, double quote) {
    if (num_slippage_params >= MAX_SLIPPAGE_PARAMS) {
        fprintf(stderr, "Error: Maximum number of slippage params reached.\n");
        return;
    }
    slippage_params[num_slippage_params].base = base;
    slippage_params[num_slippage_params].quote = quote;
    num_slippage_params++;
}

double simulate_slippage(double amount, int param_index) {
    if (param_index < 0 || param_index >= num_slippage_params) {
        fprintf(stderr, "Error: Invalid slippage parameter index.\n");
        return amount;
    }
    double base_price = slippage_params[param_index].base;
    double quote_price = slippage_params[param_index].quote;
    double slippage_amount = amount * (base_price + quote_price);
    return amount - slippage_amount;
}

int main() {
    // Example usage
    add_slippage_param(1.0, 0.01);
    add_slippage_param(1.1, 0.02);
    printf("Simulated slippage for 100 units at param 0: %f\n", simulate_slippage(100, 0));
    printf("Simulated slippage for 100 units at param 1: %f\n", simulate_slippage(100, 1));
    return 0;
}
