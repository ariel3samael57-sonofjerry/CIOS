#pragma once
#include <stdint.h>

/* AIFS v1/v2 persistent FS on a block device */
int  diskfs_mount(void);          /* load directory into VFS */
int  diskfs_sync(void);           /* write VFS files back to disk */
int  diskfs_format(void);         /* create empty FS on device */
int  diskfs_mkdir(const char *path); /* AIFS v2: record directory marker */
void diskfs_report(void);
