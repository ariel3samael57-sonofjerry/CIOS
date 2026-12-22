#include <stdint.h>
#include <stddef.h>

typedef struct {
    uint8_t *base;
    size_t size;
    size_t used;
} skynet_mem_t;

void skynet_mem_init(skynet_mem_t *m, uint8_t *base, size_t size) {
    if (m) {
        m->base = base;
        m->size = size;
        m->used = 0;
    }
}

void *skynet_mem_alloc(skynet_mem_t *m, size_t size) {
    if (!m || !m->base || size == 0) return NULL;
    if (m->used + size > m->size) return NULL;
    void *ptr = m->base + m->used;
    m->used += size;
    return ptr;
}

void skynet_mem_free(skynet_mem_t *m, void *ptr) {
    if (!m || !ptr) return;
    uint8_t *p = (uint8_t *)ptr;
    if (p < m->base || p >= m->base + m->size) return;
    size_t offset = p - m->base;
    if (offset < m->used) {
        m->used = offset;
    }
}

size_t skynet_mem_used(const skynet_mem_t *m) {
    if (!m) return 0;
    return m->used;
}

size_t skynet_mem_free_space(const skynet_mem_t *m) {
    if (!m) return 0;
    if (m->used > m->size) return 0;
    return m->size - m->used;
}
