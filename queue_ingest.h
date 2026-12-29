
#include <stddef.h>

/* Result of an ingest run. */
typedef struct {
    unsigned ingested;   /* Number of newly ingested items */
    unsigned duplicate;  /* Number of items skipped as duplicates */
    unsigned skipped;    /* Number of items skipped for other reasons */
} ingest_counts_t;

/* Run the child‑2 ingest on the current backlog.
 * The function drains the backlog, fills *out with the counts,
 * and leaves the backlog empty for the next call. */
void ingest_backlog(ingest_counts_t *out);

/* Helper used by tests to prime the backlog with a known pattern.
 * The pattern includes intentional duplicates to verify counting. */
void ingest_backlog_init(void);

#endif /* QUEUE_INGEST_H */
