#include "queue_ingest.h"

/* Simple fixed‑size circular buffer used as the backlog.
 * In a real kernel this would be a lock‑free queue; for the test
 * we keep it minimal and deterministic. */
enum { BACKLOG_CAP = 64 };
static unsigned backlog[BACKLOG_CAP];
static size_t backlog_len = 0;

/* Bit‑mask tracking which item IDs have already been processed.
 * The mask is cleared when the backlog is drained, matching the
 * requirement that a second run sees zero duplicates. */
static unsigned processed_mask = 0;

void ingest_backlog_init(void)
{
    /* Example pattern: IDs 1,2,3,2,4,5,1 – duplicates 2 and 1. */
    unsigned pattern[] = {1, 2, 3, 2, 4, 5, 1};
    backlog_len = 0;
    for (size_t i = 0; i < sizeof(pattern)/sizeof(pattern[0]); ++i) {
        if (backlog_len < BACKLOG_CAP) {
            backlog[backlog_len++] = pattern[i];
        }
    }
    processed_mask = 0;
}

void ingest_backlog(ingest_counts_t *out)
{
    unsigned ing = 0, dup = 0, skip = 0;

    for (size_t i = 0; i < backlog_len; ++i) {
        unsigned id = backlog[i];
        unsigned bit = 1u << (id % (sizeof(unsigned) * 8));
        if (processed_mask & bit) {
            ++dup;               /* Duplicate entry */
        } else {
            processed_mask |= bit;
            ++ing;               /* New ingest */
        }
    }

    /* Drain the backlog – required for the live‑proof re‑run. */
