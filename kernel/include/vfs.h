#pragma once
#include <stdint.h>

void vfs_init(void);
int  vfs_list(char *out, int max);
int  vfs_list_cwd(char *out, int max); /* names in current directory only */
int  vfs_read(const char *path, char *buf, int max);
int  vfs_write(const char *path, const char *data, int len);
int  vfs_unlink(const char *path); /* Phase AT */
int  vfs_read_raw(const char *path, uint8_t *buf, int max);
int  vfs_is_dir(const char *path); /* 1 if path names a directory, 0 otherwise */
int  vfs_put_blob(const char *path, const uint8_t *data, uint32_t len);
int  vfs_mkdir(const char *path);
int  vfs_chdir(const char *path);
const char *vfs_getcwd(void);
/* Resolve relative/absolute to normalized absolute path into dst */
int  vfs_resolve(const char *path, char *dst, int max);
