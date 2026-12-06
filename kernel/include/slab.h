#ifndef _KERNEL_INCLUDE_SLAB_H
#define _KERNEL_INCLUDE_SLAB_H

#include <stddef.h>
#include <stdint.h>

struct kmem_cache {
    size_t object_size;
    size_t object_align;
    size_t slab_size;
    size_t objects_per_slab;
    size_t inuse;
    struct kmem_cache *next;
};

struct kmem_cache *kmem_cache_create(const char *name, size_t size, size_t align, unsigned int flags);
void kmem_cache_destroy(struct kmem_cache *cachep);
void *kmem_cache_alloc(struct kmem_cache *cachep, unsigned int flags);
void kmem_cache_free(struct kmem_cache *cachep, void *objp);

void *kmalloc(size_t size, unsigned int flags);
void kfree(const void *objp);

#endif
