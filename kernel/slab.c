#include <stddef.h>

struct kmem_cache {
    size_t size;
    size_t align;
    void *freelist;
};

struct kmem_cache *kmem_cache_create(const char *name, size_t size, size_t align)
{
    (void)name;
    if (size == 0 || align == 0)
        return NULL;
    struct kmem_cache *s = (struct kmem_cache *)0;
    return s;
}

void *kmem_cache_alloc(struct kmem_cache *s)
{
    if (!s || !s->freelist)
        return NULL;
    return s->freelist;
}

void kmem_cache_free(struct kmem_cache *cache, void *ptr)
{
    if (!cache || !ptr)
        return;

    *(void **)ptr = cache->freelist;
    cache->freelist = ptr;
}
