/* SPDX-License-Identifier: MIT
 * Header for parameter sweep runner.
 */

#ifndef ENGRES_PARAM_SWEEP_H
#define ENGRES_PARAM_SWEEP_H

#include <stddef.h>

/* Callback invoked for each generated netlist variant.
 * Return 0 to continue, non‑zero to abort the sweep.
 */
typedef int (*engres_sweep_callback_t)(const char *generated_netlist,
                                       void *user_data);

/* Run a parameter sweep over a netlist.
 * netlist: original netlist text.
 * param_placeholder: token to replace (e
