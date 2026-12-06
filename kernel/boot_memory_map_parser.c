/*
 * Copyright (c) 2023 Your Name <your.email@example.com>
 *
 * SPDX-License-Identifier: MIT
 */

#include "boot_memory_map.h"
#include "memory.h"

void parse_boot_memory_map(void) {
    // Placeholder implementation
    struct MemoryRegion regions[] = {
        { .start = 0x00000000, .end = 0x1FFFFFFF },
        { .start = 0x20000000, .end = 0x3FFFFFFF },
        { .start = 0x40000000, .end = 0x5FFFFFFF },
    };

    int num_regions = sizeof(regions) / sizeof(regions[0]);

    for (int i = 0; i < num_regions; i++) {
        add_memory_region(&regions[i]);
    }
}

void add_memory_region(struct MemoryRegion *region) {
    // Placeholder implementation
    printf("Memory region: %lx-%lx\n", region->start, region->end);
}
