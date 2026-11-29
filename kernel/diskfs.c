/*
 * AIFS — CIOS Image File System
 * v1: flat files
 * v2: longer names, more files, directory markers, larger payloads
 *
 * Sector 0: superblock
 * Sector 1+: directory (64-byte entries)
 * Then file data in subsequent sectors.
 *
 * vnode port (CIOS dev queue job #133): AIFS no longer loads its files
 * into the ramfs. diskfs_mount() reads the superblock + directory into
 * memory, builds one stable vnode per directory entry, and mounts the
 * root at /disk via vfs_mount(); path walk (vfs_lookup) crosses the
 * mount and every AIFS file is served by the ops below. File data
 * stays on disk and is read/written sector by sector on demand.
 * Mutating ops write file data through to disk immediately and mark
 * the directory dirty; diskfs_sync() writes the dirty directory +
 * superblock back. mkdir/create/unlink flush the directory at once.
 * The on-disk format is unchanged (AIFS v2).
 *
 * Behaviour change vs the old load-into-VFS path: AIFS files now live
 * under /disk/ (e.g. /disk/disk.txt) instead of the VFS root, and the
 * ramfs is no longer a mirror of the disk — diskfs_sync() no longer
 * snapshots VFS names. Directory entries are flat (no subdirectories);
 * a directory marker entry lists as "name/" and reads as empty.
 */
#include "include/diskfs.h"
#include "include/block.h"
#include "include/bcache.h" /* #138: all disk I/O via the cache */
#include "include/vfs.h"
#include "include/vnode.h"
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

/* In-memory directory (the dirty store) + one stable vnode per entry. */
static struct dirent64 aifs_dir[AIFS_MAX_FILES];
static uint32_t aifs_nfiles;
static uint32_t aifs_next_lba = DATA_START;
static int aifs_dirty;
static struct vnode aifs_root;
static struct vnode aifs_vnodes[AIFS_MAX_FILES];

static const struct vnode_ops aifs_vnode_ops;
static int aifs_flush_dir(void);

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

/* 1 if `name` cannot be an AIFS entry name: empty, too long, or has '/'. */
static int aifs_name_bad(const char *name) {
    int i = 0;
    if (!name || !name[0])
        return 1;
    while (name[i]) {
        if (name[i] == '/')
            return 1;
        i++;
        if (i >= AIFS_NAME)
            return 1;
    }
    return 0;
}

static int aifs_name_eq(const char *a, const char *b) {
    int i = 0;
    while (a[i] && b[i]) {
        if (a[i] != b[i])
            return 0;
        i++;
    }
    return a[i] == b[i];
}

/* Slot of the entry named `name`, or -1. Empty slots are skipped. */
static int aifs_find(const char *name) {
    int i;
    for (i = 0; i < AIFS_MAX_FILES; i++) {
        if (!aifs_dir[i].name[0])
            continue;
        if (aifs_name_eq(aifs_dir[i].name, name))
            return i;
    }
    return -1;
}

static int aifs_free_slot(void) {
    int i;
    for (i = 0; i < AIFS_MAX_FILES; i++) {
        if (!aifs_dir[i].name[0])
            return i;
    }
    return -1;
}

/* Slot index for a live file vnode, or -1 for the root / stale / bad. */
static int aifs_slot_of(struct vnode *vn) {
    int slot;
    if (!vn || vn == &aifs_root)
        return -1;
    slot = (int)(uintptr_t)vn->data - 1;
    if (slot < 0 || slot >= AIFS_MAX_FILES)
        return -1;
    if (vn != &aifs_vnodes[slot])
        return -1;
    if (!aifs_dir[slot].name[0])
        return -1; /* entry was unlinked */
    return slot;
}

/* (Re)build the vnode for entry `slot` from the in-memory directory. */
static void aifs_vnode_refresh(int slot) {
    struct vnode *vn = &aifs_vnodes[slot];
    struct dirent64 *de = &aifs_dir[slot];
    vn->ops = de->name[0] ? &aifs_vnode_ops : 0;
    vn->data = (void *)(uintptr_t)(slot + 1);
    vn->refcount = 0;
    vn->mode = (de->flags & AIFS_F_DIR) ? VFS_MODE_DIR : VFS_MODE_FILE;
    vn->uid = 0;
    vn->gid = 0;
    vn->flags = (de->flags & AIFS_F_DIR) ? VN_DIR : 0;
}

static void aifs_vnode_refresh_all(void) {
    int i;
    aifs_root.ops = &aifs_vnode_ops;
    aifs_root.data = 0;
    aifs_root.refcount = 0;
    aifs_root.mode = VFS_MODE_DIR;
    aifs_root.uid = 0;
    aifs_root.gid = 0;
    aifs_root.flags = VN_DIR;
    for (i = 0; i < AIFS_MAX_FILES; i++)
        aifs_vnode_refresh(i);
}

/* ---- vnode ops ---- */

static int aifs_lookup(struct vnode *dir, const char *name, struct vnode **out) {
    int slot;
    if (!dir || !name || !out || !name[0])
        return -1;
    if (dir != &aifs_root)
        return -1; /* flat fs: no subdirectories */
    if (aifs_name_bad(name))
        return -1;
    slot = aifs_find(name);
    if (slot < 0)
        return -1;
    *out = &aifs_vnodes[slot];
    return 0;
}

static int aifs_read(struct vnode *vn, uint8_t *buf, uint32_t len, uint32_t off) {
    int slot = aifs_slot_of(vn);
    struct dirent64 *de;
    uint8_t sec[512];
    uint32_t done = 0;
    if (slot < 0 || !buf)
        return -1;
    de = &aifs_dir[slot];
    if (de->flags & AIFS_F_DIR)
        return -1;
    if (off >= de->size)
        return 0;
    if (len > de->size - off)
        len = de->size - off;
    while (done < len) {
        uint32_t pos = off + done;
        uint32_t lba = de->lba + pos / 512;
        uint32_t so = pos % 512;
        uint32_t chunk = len - done;
        uint32_t j;
        if (chunk > 512 - so)
            chunk = 512 - so;
        if (bcache_read(lba, sec, 1))
            return -1;
        for (j = 0; j < chunk; j++)
            buf[done + j] = sec[so + j];
        done += chunk;
    }
    return (int)done;
}

static int aifs_write(struct vnode *vn, const uint8_t *buf, uint32_t len, uint32_t off) {
    int slot = aifs_slot_of(vn);
    struct dirent64 *de;
    uint8_t sec[512];
    uint32_t done = 0;
    if (slot < 0 || !buf)
        return -1;
    de = &aifs_dir[slot];
    if (de->flags & AIFS_F_DIR)
        return -1;
    if (off != 0) {
        /* In-place only, inside the current size. */
        if (off > de->size || len > de->size - off)
            return -1;
        while (done < len) {
            uint32_t pos = off + done;
            uint32_t lba = de->lba + pos / 512;
            uint32_t so = pos % 512;
            uint32_t chunk = len - done;
            uint32_t j;
            if (chunk > 512 - so)
                chunk = 512 - so;
            if (bcache_read(lba, sec, 1))
                return -1;
            for (j = 0; j < chunk; j++)
                sec[so + j] = buf[done + j];
            if (bcache_write(lba, sec, 1))
                return -1;
            done += chunk;
        }
        return (int)len;
    }
    /* Offset 0 replaces the file: fresh sectors at the end of the data
       area (the old ones leak until a future compaction job). The
       directory entry is updated in memory and marked dirty; the
       directory itself is flushed by diskfs_sync(). */
    if (len == 0) {
        de->size = 0;
        aifs_dirty = 1;
        return 0;
    }
    {
        uint32_t nsec = (len + 511) / 512;
        uint32_t base = aifs_next_lba;
        while (done < len) {
            uint32_t chunk = len - done;
            uint32_t j;
            int k;
            if (chunk > 512)
                chunk = 512;
            for (k = 0; k < 512; k++)
                sec[k] = 0;
            for (j = 0; j < chunk; j++)
                sec[j] = buf[done + j];
            if (bcache_write(base + done / 512, sec, 1))
                return -1;
            done += chunk;
        }
        de->lba = base;
        de->sectors = nsec;
        de->size = len;
        aifs_next_lba += nsec;
        aifs_dirty = 1;
        return (int)len;
    }
}

static int aifs_readdir(struct vnode *dir, char *out, uint32_t max) {
    uint32_t pos = 0;
    int i;
    if (!dir || !out || max == 0)
        return -1;
    if (dir != &aifs_root)
        return -1; /* flat fs: subdirectories list empty */
    for (i = 0; i < AIFS_MAX_FILES; i++) {
        const char *n = aifs_dir[i].name;
        int len = 0;
        int s;
        if (!n[0])
            continue;
        while (n[len] && len < AIFS_NAME)
            len++;
        if (pos + (uint32_t)len + 3 >= max)
            break;
        for (s = 0; s < len; s++)
            out[pos++] = n[s];
        if (aifs_dir[i].flags & AIFS_F_DIR)
            out[pos++] = '/';
        out[pos++] = '\n';
    }
    out[pos] = 0;
    return (int)pos;
}

static int aifs_mkdir(struct vnode *dir, const char *name) {
    int slot;
    if (dir != &aifs_root || aifs_name_bad(name))
        return -1;
    slot = aifs_find(name);
    if (slot >= 0)
        return (aifs_dir[slot].flags & AIFS_F_DIR) ? 0 : -1;
    slot = aifs_free_slot();
    if (slot < 0)
        return -1;
    name_copy(aifs_dir[slot].name, name);
    aifs_dir[slot].size = 0;
    aifs_dir[slot].lba = 0;
    aifs_dir[slot].sectors = 0;
    aifs_dir[slot].flags = AIFS_F_DIR;
    aifs_nfiles++;
    aifs_vnode_refresh(slot);
    return aifs_flush_dir();
}

static int aifs_create(struct vnode *dir, const char *name) {
    int slot;
    if (dir != &aifs_root || aifs_name_bad(name))
        return -1;
    slot = aifs_find(name);
    if (slot >= 0)
        return (aifs_dir[slot].flags & AIFS_F_DIR) ? -1 : 0;
    slot = aifs_free_slot();
    if (slot < 0)
        return -1;
    name_copy(aifs_dir[slot].name, name);
    aifs_dir[slot].size = 0;
    aifs_dir[slot].lba = 0;
    aifs_dir[slot].sectors = 0;
    aifs_dir[slot].flags = 0;
    aifs_nfiles++;
    aifs_vnode_refresh(slot);
    return aifs_flush_dir();
}

static int aifs_unlink(struct vnode *dir, const char *name) {
    int slot;
    if (dir != &aifs_root || aifs_name_bad(name))
        return -1;
    slot = aifs_find(name);
    if (slot < 0)
        return -1;
    aifs_dir[slot].name[0] = 0;
    aifs_dir[slot].size = 0;
    aifs_dir[slot].lba = 0;
    aifs_dir[slot].sectors = 0;
    aifs_dir[slot].flags = 0;
    aifs_nfiles--;
    aifs_vnode_refresh(slot);
    return aifs_flush_dir();
}

static const struct vnode_ops aifs_vnode_ops = {
    aifs_lookup, aifs_read, aifs_write, aifs_readdir,
    aifs_mkdir, aifs_create, aifs_unlink
};

/* ---- on-disk directory ---- */

/* Read sectors 1..8 into the in-memory directory; count live entries
   and find the next free data lba. */
static int aifs_load_dir(void) {
    uint32_t s;
    int i;
    for (s = 0; s < DIR_SECTORS; s++) {
        if (bcache_read(1 + s, (uint8_t *)aifs_dir + s * 512, 1))
            return -1;
    }
    aifs_nfiles = 0;
    aifs_next_lba = DATA_START;
    for (i = 0; i < AIFS_MAX_FILES; i++) {
        uint32_t end;
        if (!aifs_dir[i].name[0])
            continue;
        aifs_nfiles++;
        if (aifs_dir[i].flags & AIFS_F_DIR)
            continue;
        end = aifs_dir[i].lba + aifs_dir[i].sectors;
        if (end > aifs_next_lba)
            aifs_next_lba = end;
    }
    aifs_dirty = 0;
    aifs_vnode_refresh_all();
    return 0;
}

/* Write the in-memory directory + superblock back to disk. */
static int aifs_flush_dir(void) {
    uint32_t s;
    uint8_t sec[512];
    int k;
    struct superblock *sb;
    for (s = 0; s < DIR_SECTORS; s++) {
        if (bcache_write(1 + s, (uint8_t *)aifs_dir + s * 512, 1))
            return -1;
    }
    for (k = 0; k < 512; k++)
        sec[k] = 0;
    sb = (struct superblock *)sec;
    sb->magic = AIFS_MAGIC;
    sb->version = AIFS_VERSION;
    sb->nfiles = aifs_nfiles;
    sb->data_lba = DATA_START;
    if (bcache_write(0, sec, 1))
        return -1;
    aifs_dirty = 0;
    return 0;
}

/* ---- public API ---- */

int diskfs_format(void) {
    struct block_dev *d = block_get();
    uint32_t i;
    if (!d) return -1;
    uint8_t zero[512];
    for (i = 0; i < 512; i++) zero[i] = 0;
    struct superblock *sb = (struct superblock *)zero;
    sb->magic = AIFS_MAGIC;
    sb->version = AIFS_VERSION;
    sb->nfiles = 0;
    sb->data_lba = DATA_START;

    if (bcache_write(0, zero, 1)) return -1;
    for (i = 0; i < 512; i++) zero[i] = 0;
    for (uint32_t s = 1; s < DATA_START; s++)
        if (bcache_write(s, zero, 1)) return -1;
    /* Reset the in-memory table to match the blank disk. */
    for (i = 0; i < sizeof(aifs_dir); i++)
        ((uint8_t *)aifs_dir)[i] = 0;
    aifs_nfiles = 0;
    aifs_next_lba = DATA_START;
    aifs_dirty = 0;
    aifs_vnode_refresh_all();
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
        /* Seed the fresh fs with its marker file, like before. */
        if (aifs_create(&aifs_root, "disk.txt") < 0) {
            dwrite("diskfs: seed failed\n");
            return -1;
        }
        {
            struct vnode *tvn = 0;
            const char *msg = "Created by CIOS diskfs format (AIFS v2)\n";
            uint32_t mlen = 0;
            while (msg[mlen]) mlen++;
            if (aifs_lookup(&aifs_root, "disk.txt", &tvn) < 0 || !tvn)
                return -1;
            if (aifs_write(tvn, (const uint8_t *)msg, mlen, 0) < 0)
                return -1;
        }
        if (aifs_flush_dir() < 0) {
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

    if (aifs_load_dir() < 0)
        return -1;
    vfs_unmount("/disk"); /* re-mount refreshes the root */
    if (vfs_mount("/disk", &aifs_root) < 0) {
        dwrite("diskfs: vfs_mount failed\n");
        return -1;
    }
    mounted = 1;
    dwrite("diskfs: mounted v");
    ddec(fs_version);
    dwrite(" files=");
    ddec(aifs_nfiles);
    dwrite(" under /disk\n");
    return 0;
}

int diskfs_sync(void) {
    struct block_dev *d = block_get();
    if (!d || !mounted) return -1;

    if (aifs_flush_dir() < 0) return -1;
    dwrite("diskfs: synced ");
    ddec(aifs_nfiles);
    dwrite(" entries (AIFS v2)\n");
    return 0;
}

int diskfs_mkdir(const char *path) {
    const char *p = path;
    if (!path || !path[0]) return -1;
    while (*p == '/') p++;
    if (p[0] == 'd' && p[1] == 'i' && p[2] == 's' && p[3] == 'k' &&
        (p[4] == '/' || p[4] == 0)) {
        /* Under the AIFS mount (flat: one segment only). */
        const char *base;
        const char *s;
        if (p[4] == 0) return 0; /* "/disk" itself */
        base = p + 5;
        if (!base[0]) return -1;
        s = base;
        while (*s) {
            if (*s == '/') return -1;
            s++;
        }
        if (!mounted) return -1;
        return aifs_mkdir(&aifs_root, base);
    }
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
