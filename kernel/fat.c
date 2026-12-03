/*
 * FAT filesystem support for the CIOS kernel
 *
 * Copyright (C) 2023 Your Name <your.email@example.com>
 *
 * This program is free software; you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation; either version 2 of the License, or
 * (at your option) any later version.
 */

#include "fat.h"
#include "disk.h"
#include "log.h"

static uint32_t fat_get_cluster_size(struct fat_fs *fs, uint32_t cluster) {
    return fs->cluster_size;
}

static uint32_t fat_read_sector(struct fat_fs *fs, uint32_t sector, void *buffer) {
    return disk_read(fs->device, sector, buffer);
}

int fat_chain_walk(struct fat_fs *fs, uint32_t start_cluster, uint32_t *clusters, size_t max_clusters) {
    uint32_t current_cluster = start_cluster;
    size_t count = 0;

    while (current_cluster != FAT_EOF && count < max_clusters) {
        clusters[count++] = current_cluster;
        uint32_t next_cluster = fat_get_next_cluster(fs, current_cluster);
        if (next_cluster == FAT_ERROR) {
            log_error("Failed to get next cluster");
            return -1;
        }
        current_cluster = next_cluster;
    }

    return count;
}

uint32_t fat_get_next_cluster(struct fat_fs *fs, uint32_t cluster) {
    // Implement logic to read the FAT table and get the next cluster
    // Return FAT_EOF if end of chain, FAT_ERROR on error
    return FAT_EOF;
}
