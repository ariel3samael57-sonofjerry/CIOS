/* Unit tests for the volume profile analysis module.
 *
 * These tests verify that the public API of the volume profile
 * implementation is present and behaves as expected for a simple
 * deterministic input set. The implementation resides in
 * src/volume_profile.c and is exposed via src/volume_profile.h.
 */

#include "volume_profile.h"

/* Test that the macro defining the maximum number of bins is sane. */
static void test_max_bins_defined(void) {
    /* The implementation should define VOLUME_PROFILE_MAX_BINS as a
     * positive integer. */
    assert(VOLUME_PROFILE_MAX_BINS > 0);
}

/* Test a basic volume profile computation.
 *
 * Given a set of price levels and associated volumes, the profile
 * should aggregate the total volume correctly. The test uses a
 * trivial three‑point dataset where the expected total volume is
 * the sum of the input volumes.
 */
static void test_basic_profile(void) {
    const double prices[]  = {100.0, 101.0, 102.0};
    const double volumes[] = {10.0, 20.0, 30.0};
    const size_t  count    = sizeof(prices) / sizeof(prices[0]);
    double total_volume = 0.0;

    /* The API is expected to fill `total_volume` with the sum of the
     * provided volumes. */
    int rc = volume_profile_compute(prices, volumes, count, &total_volume);
    assert(rc == 0);
    assert(total_volume == 60.0);
}

int main(void) {
    test_max_bins_defined();
    test_basic_profile();
    return 0;
}
