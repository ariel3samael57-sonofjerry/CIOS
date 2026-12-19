/* Paper Krakenbot Parabolic SAR Trailing Logic
 * Freestanding C11, no libc dependencies.
 */

#include <stdint.h>
#include <stdbool.h>

#define SAR_AF_INIT   0.02
#define SAR_AF_STEP   0.02
#define SAR_AF_MAX    0.20

typedef enum {
    SAR_DIR_LONG  = 1,
    SAR_DIR_SHORT = -1,
    SAR_DIR_NONE  = 0
} sar_dir_t;

typedef struct {
    double sar;       /* current SAR value */
    double ep;        /* extreme point */
    double af;        /* acceleration factor */
    sar_dir_t dir;    /* current direction */
    bool initialized; /* first valid bar processed */
} sar_state_t;

/* Initialize SAR state for a new position */
static inline void sar_init(sar_state_t *s, sar_dir_t dir, double entry_price)
{
    s->dir = dir;
    s->af = SAR_AF_INIT;
    s->initialized = true;

    if (dir == SAR_DIR_LONG) {
        s->sar = entry_price;      /* SAR starts at entry for long */
        s->ep = entry_price;       /* EP starts at entry */
    } else if (dir == SAR_DIR_SHORT) {
        s->sar = entry_price;      /* SAR starts at entry for short */
        s->ep = entry_price;       /* EP starts at entry */
    } else {
        s->sar = 0.0;
        s->ep = 0.0;
        s->initialized = false;
    }
}

/* Update SAR with new high/low; returns true if reversal occurred */
bool sar_update(sar_state_t *s, double high, double low)
{
    if (!s->initialized) {
        return false;
    }

    double prev_sar = s->sar;
    bool reversed = false;

    if (s->dir == SAR_DIR_LONG) {
        /* Check for reversal: low penetrates SAR */
        if (low <= s->sar) {
            /* Reverse to short */
            s->dir = SAR_DIR_SHORT;
            s->sar = s->ep;        /* SAR becomes prior EP */
            s->ep = low;           /* New EP is current low */
            s->af = SAR_AF_INIT;   /* Reset AF */
            reversed = true;
        } else {
            /* Continue long: update SAR */
            s->sar = s->sar + s->af * (s->ep - s->sar);

            /* SAR cannot exceed prior two lows */
            if (s->sar > low) {
                s->sar = low;
            }

            /* Update EP and AF if new high */
            if (high > s->ep) {
                s->ep = high;
                s->af += SAR_AF_STEP;
                if (s->af > SAR_AF_MAX) {
                    s->af = SAR_AF_MAX;
                }
            }
        }
    } else { /* SAR_DIR_SHORT */
        /* Check for reversal: high penetrates SAR */
        if (high >= s->sar) {
            /* Reverse to long */
            s->dir = SAR_DIR_LONG;
            s->sar = s->ep;        /* SAR becomes prior EP */
            s->ep = high;          /* New EP is current high */
            s->af = SAR_AF_INIT;   /* Reset AF */
            reversed = true;
        } else {
            /* Continue short: update SAR */
            s->sar = s->sar + s->af * (s->ep - s->sar);

            /* SAR cannot go below prior two highs */
            if (s->sar < high) {
                s->sar = high;
            }

            /* Update EP and AF if new low */
            if (low < s->ep) {
                s->ep = low;
                s->af += SAR_AF_STEP;
                if (s->af > SAR_AF_MAX) {
                    s->af = SAR_AF_MAX;
                }
            }
        }
    }

    return reversed;
}

/* Get current trailing stop price */
static inline double sar_stop(const sar_state_t *s)
{
    return s->initialized ? s->sar : 0.0;
}

/* Get current direction */
static inline sar_dir_t sar_direction(const sar_state_t *s)
{
    return s->dir;
}

/* Check if stop would be hit at given price */
bool sar_stop_hit(const sar_state_t *s, double price)
{
    if (!s->initialized) {
        return false;
    }
    if (s->dir == SAR_DIR_LONG) {
        return price <= s->sar;
    } else {
        return price >= s->sar;
    }
}

