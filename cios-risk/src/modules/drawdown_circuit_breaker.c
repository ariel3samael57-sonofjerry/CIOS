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
#include <string.h>
#include <math.h>
#include "cios-model/include/cios-model.h"
#include "cios-risk/include/cios-risk.h"

static double calculate_drawdown(double current_value, double previous_high) {
    return ((previous_high - current_value) / previous_high) * 100;
}

void check_drawdown_and_halt_paper_trading(void) {
    double current_value = get_current_asset_value();
    double previous_high = get_previous_high_asset_value();
    double drawdown_threshold = 5.0; // Example threshold

    double drawdown = calculate_drawdown(current_value, previous_high);

    if (drawdown > drawdown_threshold) {
        printf("Drawdown exceeded threshold. Halting paper trading.\n");
        stop_paper_trading();
    } else {
        printf("Drawdown within acceptable limits. Proceeding with paper trading.\n");
    }
}

int main(int argc, char *argv[]) {
    check_drawdown_and_halt_paper_trading();
    return 0;
}
