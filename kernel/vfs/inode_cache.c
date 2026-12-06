/*
 * Copyright (c) 2023 Your Name <your.email@example.com>
 *
 * Permission to use, copy, modify, and distribute this software for any
 * purpose with or without fee is hereby granted, provided that the above
 * copyright notice and this permission notice appear in all copies.
 *
 * THE SOFTWARE IS PROVIDED "AS IS" AND THE AUTHOR DISCLAIMS ALL WARRANTIES
 * WITH REGARD TO THIS SOFTWARE INCLUDING ALL IMPLIED WARRANTIES OF
 * MERCHANTABILITY AND FITNESS. IN NO EVENT SHALL THE AUTHOR BE LIABLE FOR
 * ANY SPECIAL, DIRECT, INDIRECT, OR CONSEQUENTIAL DAMAGES OR ANY DAMAGES
 * WHATSOEVER RESULTING FROM LOSS OF USE, DATA OR PROFITS, WHETHER IN AN
 * ACTION OF CONTRACT, NEGLIGENCE OR OTHER TORTIOUS ACTION, ARISING OUT OF
 * OR IN CONNECTION WITH THE USE OR PERFORMANCE OF THIS SOFTWARE.
 */

#include <kernel/vfs.h>
#include <kernel/mutex.h>
#include <kernel/slab.h>

struct inode_cache {
    struct mutex lock;
    struct list_head entries;
};

static struct inode_cache inode_cache;

void init_inode_cache(void) {
    mutex_init(&inode_cache.lock);
    INIT_LIST_HEAD(&inode_cache.entries);
}

struct inode *lookup_inode(struct dentry *dentry) {
    // TODO: Implement lookup logic
    return NULL;
}

void insert_inode(struct dentry *dentry, struct inode *inode) {
    // TODO: Implement insertion logic
}
