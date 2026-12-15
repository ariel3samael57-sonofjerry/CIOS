#ifndef SKYNET_MEMORY_MAP_H
#define SKYNET_MEMORY_MAP_H

#include <stddef.h>

typedef struct {
    void *base;
    size_t size;
    unsigned flags;
} memory_map_t;

extern memory_map_t skynet_memmap[4];

#endif /* SKYNET_MEMORY_MAP_H */
