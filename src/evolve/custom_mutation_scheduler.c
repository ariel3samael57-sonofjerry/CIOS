/* SPDX-License-Identifier: MIT
 * Custom mutation scheduler for paper evolve loop.
 * Freestanding C11 implementation, no libc dependencies.
 *
 * Provides a deterministic round‑robin scheduler that can be
 * overridden by supplying a custom callback at runtime.
 *
 * The scheduler maintains an internal counter that wraps safely
 * on overflow.  The public API consists of two functions:
 *
 *   void set_mutation_callback(uint32_t (*cb)(uint32_t total));
 *   uint32_t schedule_next_mutation(uint32_t total);
 *
 * If no callback is set, the default round‑robin behaviour is used.
 */

#include <stdint.h>

/* Type for a user‑provided mutation selector. */
typedef uint32_t (*mutation_cb_t)(uint32_t total);

/* Internal state: default counter and optional user callback. */
static uint64_t rr_counter = 0;
static mutation_cb_t user_cb = (mutation_cb_t)0;

/* Set a custom mutation selection callback.
 * Passing NULL restores the default round‑robin scheduler.
 */
void set_mutation_callback(mutation_cb_t cb)
{
    user_cb = cb;
}

/* Default round‑robin selector. */
static uint32_t default_selector(uint32_t total)
{
    if (total == 0) {
        return 0;
    }
    uint32_t idx = (uint32_t)(rr_counter % total);
    rr_counter++;
    return idx;
}

/* Public scheduler entry point. */
uint32_t schedule_next_mutation(uint32_t total)
{
    if (user_cb) {
        return user_cb(total);
    }
    return default_selector(total);
}
/* End of custom_mutation_scheduler.c */
