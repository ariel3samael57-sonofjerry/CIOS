/* Job #2652 [KRAKEN], PAPER ONLY: unit tests for volatility-targeted paper
 * position sizing in src/paper/krakenbot/position_sizing.c.
 * size = equity * min(1, target_vol / vol); vol == 0 -> 0 (no trade). */
#include <stdint.h>
#include <stdio.h>

uint64_t krakenbot_position_size(uint64_t equity, uint64_t vol, uint64_t target_vol);

static int fails;
#define EXPECT_EQ(got, want) do { \
    uint64_t g_ = (got), w_ = (want); \
    if (g_ != w_) { \
        fprintf(stderr, "%s:%d: got %llu want %llu\n", __FILE__, __LINE__, \
                (unsigned long long)g_, (unsigned long long)w_); \
        fails++; \
    } \
} while (0)

int main(void) {
    /* zero volatility: refuse to size (avoid divide by zero) */
    EXPECT_EQ(krakenbot_position_size(100000, 0, 20), 0);
    /* vol at target: full equity */
    EXPECT_EQ(krakenbot_position_size(100000, 20, 20), 100000);
    /* vol below target: capped at 1x, never levered up */
    EXPECT_EQ(krakenbot_position_size(100000, 10, 20), 100000);
    EXPECT_EQ(krakenbot_position_size(100000, 1, 1000), 100000);
    /* vol 2x target: half size; 4x: quarter */
    EXPECT_EQ(krakenbot_position_size(100000, 40, 20), 50000);
    EXPECT_EQ(krakenbot_position_size(100000, 80, 20), 25000);
    /* vol 3x target: scale truncates to 3333 bp */
    EXPECT_EQ(krakenbot_position_size(90000, 60, 20), 29997);
    /* zero target or zero equity: no position */
    EXPECT_EQ(krakenbot_position_size(100000, 20, 0), 0);
    EXPECT_EQ(krakenbot_position_size(0, 20, 20), 0);
    /* monotonic: higher vol never yields a larger size */
    uint64_t prev = UINT64_MAX;
    for (uint64_t v = 1; v <= 400; v++) {
        uint64_t s = krakenbot_position_size(1000000, v, 25);
        if (s > prev) { fprintf(stderr, "non-monotonic at vol=%llu\n", (unsigned long long)v); fails++; }
        if (s > 1000000) { fprintf(stderr, "exceeds equity at vol=%llu\n", (unsigned long long)v); fails++; }
        prev = s;
    }
    if (fails) { fprintf(stderr, "%d failure(s)\n", fails); return 1; }
    puts("paper krakenbot vol scaling: ok");
    return 0;
}
