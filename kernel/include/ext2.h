/*
 * ext2.h - Definitions for the ext2 file system
 *
 * Copyright (C) 2023 Your Name <your.email@example.com>
 */

#ifndef _KERNEL_INCLUDE_EXT2_H
#define _KERNEL_INCLUDE_EXT2_H

#include <stdint.h>

/* Superblock structure */
struct ext2_super_block {
    uint32_t s_inodes_count;
    uint32_t s_blocks_count;
    uint32_t s_r_blocks_count;
    uint32_t s_free_blocks_count;
    uint32_t s_free_inodes_count;
    uint32_t s_first_data_block;
    uint32_t s_log_block_size;
    uint32_t s_blocks_per_group;
    uint32_t s_inodes_per_group;
    uint32_t s_mtime;
    uint32_t s_wtime;
    uint16_t s_mnt_count;
    uint16_t s_max_mnt_count;
    uint16_t s_magic;
    uint16_t s_state;
    uint16_t s_errors;
    uint16_t s_minor_rev_level;
    uint32_t s_lastcheck;
    uint32_t s_checkinterval;
    uint16_t s_creator_os;
    uint16_t s_rev_level;
    uint16_t s_def_resuid;
    uint16_t s_def_resgid;
};

#endif /* _KERNEL_INCLUDE_EXT2_H */
