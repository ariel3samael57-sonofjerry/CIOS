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
#include <stdbool.h>

#include "trade/veto/veto_module.h"
#include "market_signals.h"

bool negative_confluence_signal_veto(void) {
    // Placeholder implementation
    return false;
}

void register_negative_confluence_signal_veto(void) {
    register_veto_module("negative_confluence_signal", negative_confluence_signal_veto);
}
