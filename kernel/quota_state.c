/* SPDX-License-Identifier: MIT */
/*
 * Per‑account quota truth state for the packer/watchdog.
 * Accounts are 1‑based and limited to 5 (as used in tests).
 * This file is freestanding C11 and does not depend on libc.
 */

#include <stdint.h>
#include <stddef.h>

/* Maximum number of accounts supported. */
#define QUOTA_MAX_ACCOUNTS 5

/* Bit‑mask representation of quota availability.
 * Bit i (0‑based) corresponds to account i+1.
 */
static uint8_t quota_mask = 0;

/* Timestamp of the last update for each account (in seconds). */
static uint64_t quota_timestamp[QUOTA_MAX_ACCOUNTS] = {0};

/* --------------------------------------------------------------------- */
/* Set the quota availability for an account.
 *   account   – 1‑based account identifier (1‑5).
 *   available – non‑zero means quota is available.
 *   now       – current monotonic timestamp (seconds).
 */
static inline void quota_set(int account, int available, uint64_t now)
{
    if (account < 1 || account > QUOTA_MAX_ACCOUNTS)
        return;
    int idx = account - 1;
    if (available)
        quota_mask |= (1u << idx);
    else
        quota_mask &= ~(1u << idx);
    quota_timestamp[idx] = now;
}

/* Query whether quota is currently available for an account. */
static inline int quota_is_available(int account)
{
    if (account < 1 || account > QUOTA_MAX_ACCOUNTS)
        return 0;
    return (quota_mask >> (account - 1)) & 1u;
}

/* Clear stale quota recommendations.
 *   now               – current timestamp.
 *   stale_seconds     – recommendations older than this are cleared.
 */
static inline void quota_clear_stale(uint64_t now, uint64_t stale_seconds)
{
    for (int i = 0; i < QUOTA_MAX_ACCOUNTS; ++i) {
        if (quota_timestamp[i] && (now - quota_timestamp[i] >= stale_seconds)) {
            quota_mask &= ~(1u << i);
            quota_timestamp[i] = 0;
        }
    }
}

/* Public API ----------------------------------------------------------- */
void packer_watchdog
