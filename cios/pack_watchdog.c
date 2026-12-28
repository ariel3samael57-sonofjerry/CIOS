#include <stdint.h>
#include <stdbool.h>
#include <string.h>

typedef struct {
    uint32_t pack_count;
    uint64_t total_size_bytes;
    uint32_t max_pack_count;
    uint64_t max_total_size_bytes;
    bool lanes_idle;
    bool load_low;
    bool in_quiet_window;
} PackWatchdogState;

typedef struct {
    bool threshold_exceeded;
    bool repack_allowed;
    bool clone_regression_detected;
} PackWatchdogResult;

static bool is_threshold_exceeded(const PackWatchdogState *s) {
    if (!s) return false;
    return s->pack_count > s->max_pack_count ||
           s->total_size_bytes > s->max_total_size_bytes;
}

static bool is_repack_allowed(const PackWatchdogState *s) {
    if (!s) return false;
    return s->lanes_idle && s->load_low && s->in_quiet_window;
}

static bool detect_clone_regression(uint32_t pre_repack_packs, uint64_t pre_repack_size,
                                    uint32_t post_repack_packs, uint64_t post_repack_size) {
    if (post_repack_packs > pre_repack_packs ||
        post_repack_size > pre_repack_size) {
        return true;
    }
    return false;
}

PackWatchdogResult pack_watchdog_evaluate(const PackWatchdogState *state) {
    PackWatchdogResult result = {false, false, false};
    if (!state) return result;

    result.threshold_exceeded = is_threshold_exceeded(state);
    result.repack_allowed = is_repack_allowed(state);

    return result;
}

bool pack_watchdog_should_repack(const PackWatchdogState *state) {
    PackWatchdogResult r = pack_watchdog_evaluate(state);
    return r.threshold_exceeded && r.repack_allowed;
}

bool pack_watchdog_check_clone_regression(uint32_t pre_packs, uint64_t pre_size,
                                          uint32_t post_packs, uint64_t post_size) {
    return detect_clone_regression(pre_packs, pre_size, post_packs, post_size);
}

void pack_watchdog_init(PackWatchdogState *s, uint32_t max_packs, uint64_t max_size) {
    if (!s) return;
    memset(s, 0, sizeof(*s));
    s->max_pack_count = max_packs;
    s->max_total_size_bytes = max_size;
}

void pack_watchdog_update(PackWatchdogState *s, uint32_t pack_count, uint64_t total_size,
                          bool lanes_idle, bool load_low, bool in_quiet_window) {
    if (!s) return;
    s->pack_count = pack_count;
    s->total_size_bytes = total_size;
    s->lanes_idle = lanes_idle;
    s->load_low = load_low;
    s->in_quiet_window = in_quiet_window;
}

/* Test harness */
#ifdef CIOS_PACK_WATCHDOG_TEST
#include <stdio.h>

static int tests_run = 0;
static int tests_failed = 0;

#define ASSERT(cond, msg) do { \
    tests_run++; \
    if (!(cond)) { \
        tests_failed++; \
        printf("FAIL: %s\n", msg); \
    } \
} while(0)

int main(void) {
    PackWatchdogState s;
    pack_watchdog_init(&s, 100, 1024*1024);

    /* Test 1: Below threshold */
    pack_watchdog_update(&s, 50, 512*1024, true, true, true);
    ASSERT(!pack_watchdog_should_repack(&s), "Should not repack below threshold");

    /* Test 2: Above threshold but not idle */
    pack_watchdog_update(&s, 150, 2*1024*1024, false, true, true);
    ASSERT(!pack_watchdog_should_repack(&s), "Should not repack when lanes not idle");

    /* Test 3: Above threshold, idle, low load, quiet window */
    pack_watchdog_update(&s, 150, 2*1024*1024, true, true, true);
    ASSERT(pack_watchdog_should_repack(&s), "Should repack when all conditions met");

    /* Test 4: Above threshold, idle, low load, NOT quiet window */
    pack_watchdog_update(&s, 150, 2*1024*1024, true, true, false);
    ASSERT(!pack_watchdog_should_repack(&s), "Should not repack outside quiet window");

    /* Test 5: Clone regression - packs increased */
    ASSERT(pack_watchdog_check_clone_regression(100, 1024, 150, 1024),
           "Should detect pack count regression");

    /* Test 6: Clone regression - size increased */
    ASSERT(pack_watchdog_check_clone_regression(100, 1024, 100, 2048),
           "Should detect size regression");

    /* Test 7: No regression */
    ASSERT(!pack_watchdog_check_clone_regression(100, 1024, 80, 800),
           "Should not detect regression when improved");

    /* Test 8: NULL state */
    PackWatchdogResult r = pack_watchdog_evaluate(NULL);
    ASSERT(!r.threshold_exceeded && !r.repack_allowed, "NULL state should return false");

    if (tests_failed == 0) {
        printf("PASS: All %d tests passed\n", tests_run);
        return 0;
    } else {
        printf("FAIL: %d/%d tests failed\n", tests_failed, tests_run);
        return 1;
    }
}
#endif
