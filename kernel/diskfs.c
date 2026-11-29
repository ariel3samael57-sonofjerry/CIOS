/*
 * AIFS — CIOS Image File System
 * v1: flat files
 * v2: longer names, more files, directory markers, larger payloads
 *
 * Sector 0: superblock
 * Sector 1+: directory (64-byte entries)
 * Then file data in subsequent sectors.
 */
#include "include/diskfs.h"
#include "include/block.h"
#include "include/bcache.h" /* #138: all disk I/O via the cache */
#include "include/vfs.h"
#include "include/arch_hal.h"
#include <stdint.h>

#define AIFS_MAGIC     0x53464941u /* 'AIFS' LE */
#define AIFS_VERSION   2
#define AIFS_MAX_FILES 64
#define DIR_SECTORS    8
#define DATA_START     (1 + DIR_SECTORS)
#define MAX_FILE_BYTES 65536
#define AIFS_F_DIR     0x1u
#define AIFS_NAME      48

struct superblock {
    uint32_t magic;
    uint32_t version;
    uint32_t nfiles;
    uint32_t data_lba;
    uint8_t  pad[512 - 16];
} __attribute__((packed));

struct dirent64 {
    char     name[AIFS_NAME];
    uint32_t size;
    uint32_t lba;
    uint32_t sectors;
    uint32_t flags;
} __attribute__((packed));


static int mounted;
static uint32_t fs_version = AIFS_VERSION;

static void dwrite(const char *s) { arch_write(s); }
static void ddec(uint64_t v) {
    char buf[24];
    int i = 0;
    if (!v) { arch_write("0"); return; }
    while (v) { buf[i++] = '0' + (v % 10); v /= 10; }
    while (i--) {
        char c[2] = { buf[i], 0 };
        arch_write(c);
    }
}

static int name_copy(char *dst, const char *src) {
    int i = 0;
    if (!src) { dst[0] = 0; return 0; }
    while (src[i] && i < AIFS_NAME - 1) {
        dst[i] = src[i];
        i++;
    }
    dst[i] = 0;
    return i;
}

int diskfs_format(void) {
    struct block_dev *d = block_get();
    if (!d) return -1;
    uint8_t zero[512];
    for (int i = 0; i < 512; i++) zero[i] = 0;
    struct superblock *sb = (struct superblock *)zero;
    sb->magic = AIFS_MAGIC;
    sb->version = AIFS_VERSION;
    sb->nfiles = 0;
    sb->data_lba = DATA_START;
    if (bcache_write(0, zero, 1)) return -1;
    for (int i = 0; i < 512; i++) zero[i] = 0;
    for (uint32_t s = 1; s < DATA_START; s++)
        if (bcache_write(s, zero, 1)) return -1;
    mounted = 1;
    fs_version = AIFS_VERSION;
    return 0;
}

int diskfs_mount(void) {
    struct block_dev *d = block_get();
    if (!d) return -1;

    uint8_t sec[512];
    if (bcache_read(0, sec, 1)) return -1;
    struct superblock *sb = (struct superblock *)sec;
    if (sb->magic != AIFS_MAGIC) {
        dwrite("diskfs: no AIFS, formatting v2\n");
        if (diskfs_format() < 0) {
            dwrite("diskfs: format failed\n");
            return -1;
        }
        vfs_write("disk.txt", "Created by CIOS diskfs format (AIFS v2)\n", -1);
        if (diskfs_sync() < 0) {
            dwrite("diskfs: initial sync failed\n");
            return -1;
        }
        if (bcache_read(0, sec, 1)) return -1;
        sb = (struct superblock *)sec;
        if (sb->magic != AIFS_MAGIC) {
            dwrite("diskfs: magic missing after format\n");
            return -1;
        }
    }

    fs_version = sb->version ? sb->version : 1;
    uint32_t nfiles = sb->nfiles;
    if (nfiles > AIFS_MAX_FILES) nfiles = AIFS_MAX_FILES;

    /* Load directory from sectors 1.. */
    static uint8_t dirbuf[DIR_SECTORS * 512];
    for (uint32_t s = 0; s < DIR_SECTORS; s++)
        if (bcache_read(1 + s, dirbuf + s * 512, 1)) return -1;

    struct dirent64 *de = (struct dirent64 *)dirbuf;
    for (uint32_t i = 0; i < nfiles; i++) {
        if (!de[i].name[0]) continue;
        if (de[i].flags & AIFS_F_DIR) {
            /* Directory marker — expose as empty VFS note */
            char marker[AIFS_NAME + 8];
            int n = 0;
            const char *p = de[i].name;
            while (*p && n < AIFS_NAME) marker[n++] = *p++;
            if (n && marker[n - 1] != '/')
                marker[n++] = '/';
            marker[n++] = '.';
            marker[n] = 0;
            vfs_write(marker, "(dir)\n", -1);
            continue;
        }
        if (!de[i].size) continue;
        /* read file data into temp then vfs */
        static char data[MAX_FILE_BYTES];
        uint32_t sz = de[i].size;
        if (sz > MAX_FILE_BYTES - 1) sz = MAX_FILE_BYTES - 1;
        uint32_t left = sz;
        uint32_t lba = de[i].lba;
        uint32_t off = 0;
        while (left) {
            if (bcache_read(lba, sec, 1)) break;
            uint32_t chunk = left < 512 ? left : 512;
            for (uint32_t j = 0; j < chunk; j++)
                data[off + j] = (char)sec[j];
            off += chunk;
            left -= chunk;
            lba++;
        }
        data[off] = 0;
        vfs_write(de[i].name, data, (int)off);
    }
    mounted = 1;
    dwrite("diskfs: mounted v");
    ddec(fs_version);
    dwrite(" files=");
    ddec(nfiles);
    dwrite("\n");
    return 0;
}

int diskfs_sync(void) {
    struct block_dev *d = block_get();
    if (!d || !mounted) return -1;

    /* Snapshot VFS names via vfs_list */
    char list[2048];
    int ln = vfs_list(list, (int)sizeof(list) - 1);
    if (ln < 0) ln = 0;
    list[ln] = 0;

    static uint8_t dirbuf[DIR_SECTORS * 512];
    for (uint32_t i = 0; i < sizeof(dirbuf); i++) dirbuf[i] = 0;
    struct dirent64 *de = (struct dirent64 *)dirbuf;

    uint32_t nfiles = 0;
    uint32_t lba = DATA_START;
    uint8_t sec[512];

    /* Parse list lines */
    int i = 0;
    while (list[i] && nfiles < AIFS_MAX_FILES) {
        while (list[i] == ' ' || list[i] == '\n' || list[i] == '\r') i++;
        if (!list[i]) break;
        char name[AIFS_NAME];
        int ni = 0;
        while (list[i] && list[i] != '\n' && list[i] != '\r' && ni < AIFS_NAME - 1)
            name[ni++] = list[i++];
        name[ni] = 0;
        if (list[i] == '\n' || list[i] == '\r') i++;
        if (!name[0]) continue;
        /* skip pure directory placeholders ending with /. */
        int is_dir_mark = 0;
        if (ni >= 2 && name[ni - 1] == '.' && name[ni - 2] == '/')
            is_dir_mark = 1;

        if (is_dir_mark) {
            name[ni - 2] = 0; /* strip /. */
            name_copy(de[nfiles].name, name);
            de[nfiles].size = 0;
            de[nfiles].lba = 0;
            de[nfiles].sectors = 0;
            de[nfiles].flags = AIFS_F_DIR;
            nfiles++;
            continue;
        }

        static char data[MAX_FILE_BYTES];
        int n = vfs_read(name, data, MAX_FILE_BYTES - 1);
        if (n < 0) continue;
        if (n > MAX_FILE_BYTES - 1) n = MAX_FILE_BYTES - 1;

        name_copy(de[nfiles].name, name);
        de[nfiles].size = (uint32_t)n;
        de[nfiles].lba = lba;
        de[nfiles].sectors = (uint32_t)((n + 511) / 512);
        if (!de[nfiles].sectors) de[nfiles].sectors = 1;
        de[nfiles].flags = 0;

        uint32_t left = (uint32_t)n;
        uint32_t off = 0;
        uint32_t slba = lba;
        while (left) {
            for (int k = 0; k < 512; k++) sec[k] = 0;
            uint32_t chunk = left < 512 ? left : 512;
            for (uint32_t j = 0; j < chunk; j++)
                sec[j] = (uint8_t)data[off + j];
            if (bcache_write(slba, sec, 1)) return -1;
            off += chunk;
            left -= chunk;
            slba++;
        }
        lba += de[nfiles].sectors;
        nfiles++;
    }

    /* Write directory */
    for (uint32_t s = 0; s < DIR_SECTORS; s++)
        if (bcache_write(1 + s, dirbuf + s * 512, 1)) return -1;

    /* Superblock v2 */
    for (int k = 0; k < 512; k++) sec[k] = 0;
    struct superblock *sb = (struct superblock *)sec;
    sb->magic = AIFS_MAGIC;
    sb->version = AIFS_VERSION;
    sb->nfiles = nfiles;
    sb->data_lba = DATA_START;
    if (bcache_write(0, sec, 1)) return -1;

    dwrite("diskfs: synced ");
    ddec(nfiles);
    dwrite(" entries (AIFS v2)\n");
    return 0;
}

int diskfs_mkdir(const char *path) {
    if (!path || !path[0]) return -1;
    if (vfs_mkdir(path) < 0) return -1;
    if (mounted)
        return diskfs_sync();
    return 0;
}

void diskfs_report(void) {
    dwrite("diskfs: AIFS v");
    ddec(fs_version);
    dwrite(mounted ? " mounted\n" : " not mounted\n");
}
