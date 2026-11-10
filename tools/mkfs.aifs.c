/*
 * Host tool: create an AIFS v2 image for CIOS.
 * Usage: mkfs.aifs <image> [size_mb] [name=hostpath ...]
 * Names may include '/' for pseudo-directories (e.g. docs/readme.txt).
 * Prefix name with "dir:" to create a directory marker only.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <errno.h>

#define AIFS_MAGIC 0x53464941u
#define AIFS_VERSION 2
#define AIFS_MAX_FILES 64
#define AIFS_NAME 48
#define DIR_SECTORS 8
#define DATA_START  (1 + DIR_SECTORS)
#define SECTOR 512
#define AIFS_F_DIR 0x1u
#define MAX_FILE 65536

struct superblock {
    uint32_t magic;
    uint32_t version;
    uint32_t nfiles;
    uint32_t data_lba;
    uint8_t  pad[SECTOR - 16];
} __attribute__((packed));

struct dirent64 {
    char     name[AIFS_NAME];
    uint32_t size;
    uint32_t lba;
    uint32_t sectors;
    uint32_t flags;
} __attribute__((packed));

static void die(const char *m) {
    fprintf(stderr, "mkfs.aifs: %s\n", m);
    exit(1);
}

static void *xmalloc(size_t n) {
    void *p = calloc(1, n);
    if (!p) die("oom");
    return p;
}

int main(int argc, char **argv) {
    if (argc < 2) {
        fprintf(stderr,
                "Usage: %s <image> [size_mb] [name=hostpath|dir:name ...]\n"
                "  AIFS v2 image; names may contain '/'.\n"
                "  Example: %s disk.img 4 docs/readme.txt=README.md dir:docs\n",
                argv[0], argv[0]);
        return 1;
    }

    const char *img = argv[1];
    int size_mb = 4;
    int argi = 2;
    if (argi < argc) {
        char *end = 0;
        long v = strtol(argv[argi], &end, 10);
        if (end && *end == 0 && v > 0) {
            size_mb = (int)v;
            argi++;
        }
    }
    if (size_mb < 1) size_mb = 1;
    if (size_mb > 64) size_mb = 64;

    size_t img_bytes = (size_t)size_mb * 1024 * 1024;
    uint8_t *image = xmalloc(img_bytes);
    memset(image, 0, img_bytes);

    struct dirent64 *de = (struct dirent64 *)(image + SECTOR);
    uint32_t nfiles = 0;
    uint32_t lba = DATA_START;

    int have_user_files = (argi < argc);
    if (!have_user_files) {
        const char *seed_data = "Created by host mkfs.aifs\nCIOS AIFS v2\n";
        size_t n = strlen(seed_data);
        strncpy(de[0].name, "disk.txt", AIFS_NAME - 1);
        de[0].size = (uint32_t)n;
        de[0].lba = lba;
        de[0].sectors = (uint32_t)((n + SECTOR - 1) / SECTOR);
        if (!de[0].sectors) de[0].sectors = 1;
        de[0].flags = 0;
        memcpy(image + (size_t)lba * SECTOR, seed_data, n);
        lba += de[0].sectors;
        nfiles = 1;

        /* seed directory marker + file */
        strncpy(de[1].name, "docs", AIFS_NAME - 1);
        de[1].flags = AIFS_F_DIR;
        nfiles = 2;

        const char *rd = "AIFS v2 docs/readme\n";
        n = strlen(rd);
        strncpy(de[2].name, "docs/readme.txt", AIFS_NAME - 1);
        de[2].size = (uint32_t)n;
        de[2].lba = lba;
        de[2].sectors = 1;
        de[2].flags = 0;
        memcpy(image + (size_t)lba * SECTOR, rd, n);
        lba += 1;
        nfiles = 3;
    }

    for (; argi < argc && nfiles < AIFS_MAX_FILES; argi++) {
        char *spec = argv[argi];
        if (strncmp(spec, "dir:", 4) == 0) {
            const char *name = spec + 4;
            size_t nlen = strlen(name);
            if (nlen >= AIFS_NAME) nlen = AIFS_NAME - 1;
            memcpy(de[nfiles].name, name, nlen);
            de[nfiles].name[nlen] = 0;
            de[nfiles].flags = AIFS_F_DIR;
            printf("  + dir %s\n", de[nfiles].name);
            nfiles++;
            continue;
        }
        char *eq = strchr(spec, '=');
        if (!eq) {
            fprintf(stderr, "skip (need name=path or dir:name): %s\n", spec);
            continue;
        }
        *eq = 0;
        const char *name = spec;
        const char *path = eq + 1;
        FILE *f = fopen(path, "rb");
        if (!f) {
            fprintf(stderr, "cannot open %s: %s\n", path, strerror(errno));
            continue;
        }
        fseek(f, 0, SEEK_END);
        long sz = ftell(f);
        fseek(f, 0, SEEK_SET);
        if (sz < 0) sz = 0;
        if (sz > MAX_FILE) sz = MAX_FILE;
        uint8_t *buf = xmalloc((size_t)sz + 1);
        size_t rd = fread(buf, 1, (size_t)sz, f);
        fclose(f);

        size_t nlen = strlen(name);
        if (nlen >= AIFS_NAME) nlen = AIFS_NAME - 1;
        memcpy(de[nfiles].name, name, nlen);
        de[nfiles].name[nlen] = 0;
        de[nfiles].size = (uint32_t)rd;
        de[nfiles].lba = lba;
        de[nfiles].sectors = (uint32_t)((rd + SECTOR - 1) / SECTOR);
        if (!de[nfiles].sectors) de[nfiles].sectors = 1;
        de[nfiles].flags = 0;

        size_t need = (size_t)(lba + de[nfiles].sectors) * SECTOR;
        if (need > img_bytes) {
            fprintf(stderr, "image too small for %s\n", name);
            free(buf);
            break;
        }
        memcpy(image + (size_t)lba * SECTOR, buf, rd);
        lba += de[nfiles].sectors;
        nfiles++;
        free(buf);
        printf("  + %s (%zu bytes)\n", name, rd);
    }

    struct superblock *sb = (struct superblock *)image;
    sb->magic = AIFS_MAGIC;
    sb->version = AIFS_VERSION;
    sb->nfiles = nfiles;
    sb->data_lba = DATA_START;

    FILE *out = fopen(img, "wb");
    if (!out) die("cannot create image");
    if (fwrite(image, 1, img_bytes, out) != img_bytes)
        die("write failed");
    fclose(out);
    free(image);

    printf("mkfs.aifs: wrote %s (%d MiB, %u entries, AIFS v2)\n",
           img, size_mb, nfiles);
    return 0;
}
