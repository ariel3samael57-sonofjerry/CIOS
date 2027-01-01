/* SPDX-License-Identifier: MIT */
/* safety_replay.c - Shadow logging of safety decisions for organic replay */

/* This module records safety-related decisions in a fixed-size in‑memory log.
 * The log is never persisted and is intended solely for audit evidence that
 * real safety decisions have been observed during execution.  All entries are
 * stored with the execution timestamp, a decision code, and a static reason
 * string pointer supplied by the caller.  No dynamic allocation or libc
 * dependencies are used, making the code suitable for the freestanding C11
 * kernel environment.
 */

/* Maximum number of replay entries.  Chosen to fit comfortably in the
 * typical kernel data segment without exhausting memory. */
#define REPLAY_LOG_CAPACITY 256

/* Safety decision codes – extend as needed. */
enum {
    SAFETY_DECISION_ALLOW = 0,
    SAFETY_DECISION_DENY  = 1,
    SAFETY_DECISION_UNKNOWN = 2
};

/* Structure representing a single safety event. */
struct safety_event {
    unsigned long long timestamp; /* Monotonic timestamp, e.g., from a TSC. */
    int decision;                 /* One of the SAFETY_DECISION_* codes. */
    const char *reason;           /* Caller‑provided static string. */
};

/* Static log storage. */
static struct safety_event replay_log[REPLAY_LOG_CAPACITY];
static unsigned int replay_log_len = 0;

/* Record a safety decision.
 * Returns 0 on success, -1 if the log is full.
 * The caller must ensure that `reason` points to a static string that remains
 * valid for the lifetime of the kernel (no heap allocation). */
int replay_safety_decision(unsigned long long ts, int decision, const char *reason)
{
    if (replay_log_len >= REPLAY_LOG_CAPACITY)
        return -1;
    replay_log[replay_log_len].timestamp = ts;
    replay_log[replay_log_len].decision  = decision;
    replay_log[replay_log_len].reason    = reason;
    replay_log_len++;
    return 0;
}

/* Retrieve the current number of logged events. */
unsigned int replay_safety_event_count(void)
{
    return replay_log_len;
}

/* Access a logged event by index.
 * Returns pointer to the event, or NULL if index out of range. */
const struct safety_event *replay_safety_event_get(unsigned int idx)
{
    if (idx >= replay_log_len)
        return (const struct safety_event *)0;
    return &replay_log[idx];
}
/* End of safety_replay.c */
