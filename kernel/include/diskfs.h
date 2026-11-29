#pragma once
#include <stdint.h>

/* AIFS v1/v2 persistent FS on a block device (vnode port, #133). */
int  diskfs_mount(void);          /* read dir into memory, mount root at /disk */
int  diskfs_sync(void);           /* write dirty directory entries back to disk */
int  diskfs_format(void);         /* create empty FS on device */
int  diskfs_mkdir(const char *path); /* AIFS v2: /disk/<name> makes an AIFS dir marker; other paths mkdir in the ramfs */
void diskfs_report(void);
