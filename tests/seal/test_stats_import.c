#include <seal/stats.h>
#include <stdint.h>
#include <stddef.h>

static int test_mean(void) {
    uint64_t data[] = {1, 2, 3, 4, 5};
    uint64_t result = seal_stats_mean(data, 5);
    return result == 3 ? 0 : 1;
}

static int test_variance(void) {
    uint64_t data[] = {2, 4, 4, 4, 5, 5, 7, 9};
    uint64_t result = seal_stats_variance(data, 8);
    return result == 4 ? 0 : 1;
}

static int test_min_max(void) {
    uint64_t data[] = {10, 5, 20, 3, 15};
    uint64_t min = seal_stats_min(data, 5);
    uint64_t max = seal_stats_max(data, 5);
    return (min == 3 && max == 20) ? 0 : 1;
}

int main(void) {
    int failures = 0;
    failures += test_mean();
    failures += test_variance();
    failures += test_min_max();
    return failures;
}
