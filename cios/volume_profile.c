#include <stdint.h>
#include <string.h>

typedef struct {
    uint64_t price;
    uint64_t volume;
} vp_bucket_t;

typedef struct {
    vp_bucket_t *buckets;
    uint32_t count;
    uint32_t capacity;
} volume_profile_t;

int vp_init(volume_profile_t *vp, uint32_t capacity) {
    if (!vp || capacity == 0) return -1;
    vp->buckets = (vp_bucket_t*)calloc(capacity, sizeof(vp_bucket_t));
    if (!vp->buckets) return -1;
    vp->count = 0;
    vp->capacity = capacity;
    return 0;
}

void vp_free(volume_profile_t *vp) {
    if (vp && vp->buckets) {
        free(vp->buckets);
        vp->buckets = NULL;
        vp->count = 0;
        vp->capacity = 0;
    }
}

int vp_add(volume_profile_t *vp, uint64_t price, uint64_t volume) {
    if (!vp || vp->count >= vp->capacity) return -1;
    vp->buckets[vp->count].price = price;
    vp->buckets[vp->count].volume = volume;
    vp->count++;
    return 0;
}

uint64_t vp_total_volume(const volume_profile_t *vp) {
    if (!vp) return 0;
    uint64_t total = 0;
    for (uint32_t i = 0; i < vp->count; i++) {
        total += vp->buckets[i].volume;
    }
    return total;
}
