#ifndef SKYNET_VFS_H
#define SKYNET_VFS_H

#include <stddef.h>
#include <stdint.h>

typedef struct {
    const char *path;
    size_t size;
} vfs_read_req_t;

int vfs_read_stub(const vfs_read_req_t *req, uint8_t *buf, size_t buf_size);

#endif
