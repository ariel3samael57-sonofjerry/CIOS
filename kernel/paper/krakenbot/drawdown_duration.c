#include <stdint.h>
#include <stddef.h>

struct dd_duration {
    uint64_t peak_equity;
    uint64_t peak_ts;
    uint64_t current_max_duration;
    uint64_t current_drawdown_start;
    int in_drawdown;
};

void dd_duration_init(struct dd_duration *d, uint64_t initial_equity, uint64_t timestamp)
{
    d->peak_equity = initial_equity;
    d->peak_ts = timestamp;
    d->current_max_duration = 0;
    d->current_drawdown_start = 0;
    d->in_drawdown = 0;
}

void dd_duration_update(struct dd_duration *d, uint64_t equity, uint64_t timestamp)
{
    if (equity >= d->peak_equity) {
        if (d->in_drawdown) {
            uint64_t duration = timestamp - d->current_drawdown_start;
            if (duration > d->current_max_duration)
                d->current_max_duration = duration;
            d->in_drawdown = 0;
        }
        d->peak_equity = equity;
        d->peak_ts = timestamp;
    } else {
        if (!d->in_drawdown) {
            d->current_drawdown_start = timestamp;
            d->in_drawdown = 1;
        }
    }
}

uint64_t dd_duration_max(const struct dd_duration *d)
{
    return d->current_max_duration;
}

uint64_t dd_duration_current(const struct dd_duration *d, uint64_t timestamp)
{
    if (!d->in_drawdown)
        return 0;
    return timestamp - d->current_drawdown_start;
}

uint64_t dd_duration_peak_equity(const struct dd_duration *d)
{
    return d->peak_equity;
}

int dd_duration_in_drawdown(const struct dd_duration *d)
{
    return d->in_drawdown;
}

void dd_duration_reset(struct dd_duration *d, uint64_t equity, uint64_t timestamp)
{
    dd_duration_init(d, equity, timestamp);
}

#ifdef DD_DURATION_TEST
#include <assert.h>
#include <stdio.h>

int main(void)
{
    struct dd_duration d;
    dd_duration_init(&d, 10000, 1000);
    assert(dd_duration_max(&d) == 0);
    assert(dd_duration_current(&d, 2000) == 0);
    assert(!dd_duration_in_drawdown(&d));

    dd_duration_update(&d, 9000, 2000);
    assert(dd_duration_in_drawdown(&d));
    assert(dd_duration_current(&d, 2000) == 0);
    assert(dd_duration_current(&d, 3000) == 1000);

    dd_duration_update(&d, 8000, 3000);
    assert(dd_duration_current(&d, 4000) == 2000);

    dd_duration_update(&d, 11000, 5000);
    assert(!dd_duration_in_drawdown(&d));
    assert(dd_duration_max(&d) == 3000);
    assert(dd_duration_peak_equity(&d) == 11000);

    dd_duration_update(&d, 10000, 6000);
    assert(dd_duration_in_drawdown(&d));
    assert(dd_duration_current(&d, 9000) == 3000);

    dd_duration_update(&d, 12000, 10000);
    assert(!dd_duration_in_drawdown(&d));
    assert(dd_duration_max(&d) == 3000);

    printf("All tests passed\n");
    return 0;
}
#endif
