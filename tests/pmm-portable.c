#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

/* Mock pmm_portable implementation for testing */
typedef struct {
    uint8_t *base;
    size_t size;
    size_t frame_size;
    uint8_t *bitmap;
    size_t bitmap_size;
} pmm_portable_t;

static int pmm_portable_init(pmm_portable_t *pmm, uint8_t *base, size_t size, size_t frame_size) {
    if (!pmm || !base || size == 0 || frame_size == 0) return -1;
    if (size % frame_size != 0) return -1;
    
    pmm->base = base;
    pmm->size = size;
    pmm->frame_size = frame_size;
    
    size_t num_frames = size / frame_size;
    pmm->bitmap_size = (num_frames + 7) / 8;
    pmm->bitmap = (uint8_t *)calloc(pmm->bitmap_size, 1);
    if (!pmm->bitmap) return -1;
    
    return 0;
}

static void pmm_portable_destroy(pmm_portable_t *pmm) {
    if (pmm && pmm->bitmap) {
        free(pmm->bitmap);
        pmm->bitmap = NULL;
    }
}

static int pmm_portable_alloc(pmm_portable_t *pmm, uint8_t **out_frame) {
    if (!pmm || !out_frame) return -1;
    
    size_t num_frames = pmm->size / pmm->frame_size;
    for (size_t i = 0; i < num_frames; i++) {
        size_t byte_idx = i / 8;
        size_t bit_idx = i % 8;
        if (!(pmm->bitmap[byte_idx] & (1 << bit_idx))) {
            pmm->bitmap[byte_idx] |= (1 << bit_idx);
            *out_frame = pmm->base + (i * pmm->frame_size);
            return 0;
        }
    }
    return -1; /* Exhausted */
}

static int pmm_portable_free(pmm_portable_t *pmm, uint8_t *frame) {
    if (!pmm || !frame) return -1;
    
    if (frame < pmm->base || frame >= pmm->base + pmm->size) return -1;
    if ((frame - pmm->base) % pmm->frame_size != 0) return -1;
    
    size_t frame_idx = (frame - pmm->base) / pmm->frame_size;
    size_t byte_idx = frame_idx / 8;
    size_t bit_idx = frame_idx % 8;
    
    if (!(pmm->bitmap[byte_idx] & (1 << bit_idx))) return -1; /* Double free */
    
    pmm->bitmap[byte_idx] &= ~(1 << bit_idx);
    return 0;
}

/* Test functions */
static int test_alloc_free(void) {
    uint8_t mem[1024];
    pmm_portable_t pmm;
    if (pmm_portable_init(&pmm, mem, sizeof(mem), 64) != 0) return 1;
    
    uint8_t *frame;
    if (pmm_portable_alloc(&pmm, &frame) != 0) {
        pmm_portable_destroy(&pmm);
        return 1;
    }
    if (frame != mem) {
        pmm_portable_destroy(&pmm);
        return 1;
    }
    if (pmm_portable_free(&pmm, frame) != 0) {
        pmm_portable_destroy(&pmm);
        return 1;
    }
    pmm_portable_destroy(&pmm);
    return 0;
}

static int test_double_free(void) {
    uint8_t mem[1024];
    pmm_portable_t pmm;
    if (pmm_portable_init(&pmm, mem, sizeof(mem), 64) != 0) return 1;
    
    uint8_t *frame;
    if (pmm_portable_alloc(&pmm, &frame) != 0) {
        pmm_portable_destroy(&pmm);
        return 1;
    }
    if (pmm_portable_free(&pmm, frame) != 0) {
        pmm_portable_destroy(&pmm);
        return 1;
    }
    if (pmm_portable_free(&pmm, frame) == 0) { /* Should fail */
        pmm_portable_destroy(&pmm);
        return 1;
    }
    pmm_portable_destroy(&pmm);
    return 0;
}

static int test_exhaustion(void) {
    uint8_t mem[128];
    pmm_portable_t pmm;
    if (pmm_portable_init(&pmm, mem, sizeof(mem), 64) != 0) return 1;
    
    uint8_t *frames[2];
    for (int i = 0; i < 2; i++) {
        if (pmm_portable_alloc(&pmm, &frames[i]) != 0) {
            for (int j = 0; j < i; j++) pmm_portable_free(&pmm, frames[j]);
            pmm_portable_destroy(&pmm);
            return 1;
        }
    }
    uint8_t *extra;
    if (pmm_portable_alloc(&pmm, &extra) == 0) { /* Should fail */
        for (int i = 0; i < 2; i++) pmm_portable_free(&pmm, frames[i]);
        pmm_portable_destroy(&pmm);
        return 1;
    }
    for (int i = 0; i < 2; i++) pmm_portable_free(&pmm, frames[i]);
    pmm_portable_destroy(&pmm);
    return 0;
}

int main(void) {
    int failures = 0;
    if (test_alloc_free()) { printf("FAIL: test_alloc_free\n"); failures++; }
    if (test_double_free()) { printf("FAIL: test_double_free\n"); failures++; }
    if (test_exhaustion()) { printf("FAIL: test_exhaustion\n"); failures++; }
    
    if (failures == 0) {
        printf("PASS: all pmm-portable tests\n");
        return 0;
    }
    return 1;
}
