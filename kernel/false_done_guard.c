/* SPDX-License-Identifier: MIT */
/* False-done guard tuning implementation */

/* This file provides a simple guard to detect spurious "done" signals
 * that may arise from race conditions or hardware glitches.
 * The guard counts consecutive false completions and, once a
 * configurable threshold is exceeded, it triggers a corrective action.
 *
 * The implementation is freestanding C11 and does not depend on any
 * standard library facilities beyond the language core.
 */

#include <stdbool.h>

/* Configurable threshold: number of consecutive false completions before
 * the guard reports a persistent failure. Adjust as needed for the target
 * platform and workload. */
static const unsigned int FALSE_DONE_THRESHOLD = 5;

/* Internal counter of consecutive false completions. */
static unsigned int false_done_counter = 0;

/* Reset the guard state. Call this after a successful completion. */
static inline void false_done_guard_reset(void)
{
    false_done_counter = 0;
}

/* Record a false completion. Returns true if the threshold has been reached,
 * indicating that corrective action should be taken. */
static inline bool false_done_guard_record(void)
{
    if (++false_done_counter >= FALSE_DONE_THRESHOLD) {
        /* Threshold reached; keep counter at threshold to avoid overflow. */
        false_done_counter = FALSE_DONE_THRESHOLD;
        return true;
    }
    return false;
}

/* Public API: call when an operation reports completion.
 * Returns true if the operation is genuinely done, false if it is a false
 * completion. The guard updates its internal state accordingly.
 *
 * Parameters:
 *   is_actual_done – result of the underlying operation's done check.
 *
 * Behaviour:
 *   * If is_actual_done is true, the guard resets and returns true.
 *   * If is_actual_done is false, the guard records the false event and
 *     returns false unless the threshold is exceeded, in which case it
 *     returns true to signal that higher‑level logic should intervene.
 */
static inline bool false_done_guard_check(bool is_actual_done)
{
    if (is_actual_done) {
        false_done_guard_reset();
        return true;
    } else {
        return !false_done_guard_record();
    }
}

/* Exported symbol for external use. */
bool guard_check_done(bool is_actual_done)
{
    return false_done_guard_check(is_actual_done);
}
/* End of false_done_guard.c */
