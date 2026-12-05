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
#include "cios-model.h"

double calculate_vwap(double prices[], double volumes[], int count) {
    double total_volume = 0;
    double weighted_sum = 0;
    for (int i = 0; i < count; i++) {
        total_volume += volumes[i];
        weighted_sum += prices[i] * volumes[i];
    }
    return weighted_sum / total_volume;
}

void calculate_volume_profile(int prices[], int volumes[], int count, int bins[]) {
    int max_price = 0;
    for (int i = 0; i < count; i++) {
        if (prices[i] > max_price) {
            max_price = prices[i];
        }
    }
    int bin_size = max_price / (sizeof(bins) / sizeof(bins[0]));
    for (int i = 0; i < count; i++) {
        int bin_index = prices[i] / bin_size;
        bins[bin_index] += volumes[i];
    }
}
