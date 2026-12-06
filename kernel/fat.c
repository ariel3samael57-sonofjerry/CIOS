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
/*
 * FAT32 Directory Parsing Implementation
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
#include "string.h"

static int fat_parse_directory(const uint8_t *buffer, size_t buffer_size, struct fat_dirent *entry)
{
    if (buffer_size < sizeof(struct fat_dirent)) {
        return -EINVAL;
    }

    memcpy(entry, buffer, sizeof(struct fat_dirent));

    // Check if the entry is valid
    if (entry->attributes & FAT_ATTRIB_VOLUME_ID) {
        return -ENODATA;
    }

    // Convert short name to uppercase
    for (int i = 0; i < 8; i++) {
        if (entry->name[i] == ' ') break;
        entry->name[i] = toupper(entry->name[i]);
    }

    // Handle long file names
    if (entry->attributes & FAT_ATTRIB_LONG_NAME) {
        // TODO: Implement LFN parsing
        return -ENOTSUPP;
    }

    return 0;
}

int fat_read_directory(fat_volume_t *vol, uint32_t cluster, struct fat_dirent *entries, size_t max_entries)
{
    uint32_t sector = fat_cluster_to_sector(vol, cluster);
    uint8_t buffer[SECTOR_SIZE];

    while (sector != 0) {
        disk_read(vol->device, sector, buffer, SECTOR_SIZE);

        for (size_t i = 0; i < SECTOR_SIZE; i += sizeof(struct fat_dirent)) {
            if (i + sizeof(struct fat_dirent) > SECTOR_SIZE) {
                break;
            }

            struct fat_dirent entry;
            int ret = fat_parse_directory(buffer + i, sizeof(struct fat_dirent), &entry);
            if (ret != 0) {
                continue;
            }

            if (max_entries-- == 0) {
                return 0;
            }

            *entries++ = entry;
        }

        sector = fat_get_next_cluster(vol, sector);
    }

    return 0;
}
