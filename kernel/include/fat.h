/*
 * FAT32 BPB and Dirent Structures
 *
 * Copyright (C) 2023 Your Name <your.email@example.com>
 */

#ifndef _FAT_H
#define _FAT_H

struct fat_bpb {
    uint8_t jmp_boot[3];
    uint8_t oem_name[8];
    uint16_t bytes_per_sector;
    uint8_t sectors_per_cluster;
    uint16_t reserved_sectors;
    uint8_t number_of_fats;
    uint16_t root_entries;
    uint16_t total_sectors_small;
    uint8_t media_descriptor;
    uint16_t sectors_per_fat;
    uint16_t sectors_per_track;
    uint16_t heads;
    uint32_t hidden_sectors;
    uint32_t total_sectors_large;
};

struct fat_dirent {
    uint8_t name[8];
    uint8_t ext[3];
    uint8_t attributes;
    uint8_t reserved;
    uint8_t creation_time_tenth;
    uint16_t creation_time;
    uint16_t creation_date;
    uint16_t last_access_date;
    uint16_t write_time;
    uint16_t write_date;
    uint32_t start_cluster;
    uint32_t size;
};

#endif /* _FAT_H */
