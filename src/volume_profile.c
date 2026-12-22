#include <stdint.h>

typedef struct {
    uint64_t price;
    uint64_t volume;
} vp_node;

static vp_node nodes[256];
static size_t node_count;

void vp_add(uint64_t price, uint64_t vol) {
    for (size_t i = 0; i < node_count; i++) {
        if (nodes[i].price == price) {
            nodes[i].volume += vol;
            return;
        }
    }
    if (node_count < 256) {
        nodes[node_count].price = price;
        nodes[node_count].volume = vol;
        node_count++;
    }
}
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
