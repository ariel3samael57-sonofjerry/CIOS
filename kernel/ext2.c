/*
 * ext2.c - Ext2 filesystem implementation for CIOS kernel
 *
 * Copyright (C) 2023 Your Name <your.email@example.com>
 */

#include "ext2.h"
#include "fs.h"
#include "mm.h"
#include "panic.h"
#include "types.h"
#include "block.h"
#include "inode.h"

// Function to allocate an extent block
struct ext2_extent_block* ext2_alloc_extent_block(struct ext2_fs_info* fs_info) {
    // Implementation of block allocation logic here
    return NULL;
}

// Function to allocate an inode
struct ext2_inode* ext2_alloc_inode(struct ext2_fs_info* fs_info) {
    // Implementation of inode allocation logic here
    return NULL;
}

// Example usage of the above functions
void example_usage() {
    struct ext2_fs_info fs_info = { /* Initialize fs_info */ };

    struct ext2_extent_block* extent_block = ext2_alloc_extent_block(&fs_info);
    if (extent_block == NULL) {
        // Handle error
    }

    struct ext2_inode* inode = ext2_alloc_inode(&fs_info);
    if (inode == NULL) {
        // Handle error
    }

    // Use extent_block and inode as needed
}

static int ext2_write_block(struct ext2_fs *fs, block_t block, void *buf)
{
    // Implementation of writing a block to an ext2 filesystem
    return 0;
}

int ext2_write_file(struct ext2_fs *fs, ino_t inum, const char *buf, size_t len, off_t offset)
{
    struct ext2_inode *inode = ext2_get_inode(fs, inum);
    if (!inode) {
        return -ENOENT;
    }

    if (offset >= inode->i_size) {
        return -EINVAL;
    }

    size_t remaining = len;
    while (remaining > 0) {
        block_t block = ext2_block_for_byte(inode, offset);
        unsigned char *block_buf = kmalloc(BLOCK_SIZE);
        if (!block_buf) {
            return -ENOMEM;
        }

        if (ext2_read_block(fs, block, block_buf)) {
            kfree(block_buf);
            return -EIO;
        }

        size_t bytes_to_copy = min(remaining, BLOCK_SIZE - (offset % BLOCK_SIZE));
        memcpy(block_buf + (offset % BLOCK_SIZE), buf, bytes_to_copy);

        if (ext2_write_block(fs, block, block_buf)) {
            kfree(block_buf);
            return -EIO;
        }

        kfree(block_buf);
        offset += bytes_to_copy;
        remaining -= bytes_to_copy;
    }

    inode->i_size += len;
    ext2_mark_inode_dirty(fs, inum);
    return len;
}
