#include <stdint.h>
#include <stddef.h>

uint64_t vp_point_of_control(const uint64_t *prices, const uint64_t *volumes, size_t n) {
    if (!prices || !volumes || n == 0) return 0;
    uint64_t max_v = 0;
    uint64_t poc = 0;
    for (size_t i = 0; i < n; i++) {
        if (volumes[i] > max_v) {
            max_v = volumes[i];
            poc = prices[i];
        }
    }
    return poc;
}
/* paper-only; session volume profile */
static int vp_session(double *vol, int n, double *profile) {
void volume_profile_analyze(const uint64_t *prices, const uint64_t *volumes, uint32_t n) {
    (void)prices; (void)volumes; (void)n;
    /* paper krakenbot only */
}

    if (!vol || !profile || n <= 0) return 0;
    for (int i = 0; i < n; i++) profile[i] = vol[i];
    return n;
}
