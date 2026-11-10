/*
 * mkupdate — create AIUP packages with optional AIPK multi-file payload
 *
 *   mkupdate <out.pkg> <version> <payload-file>
 *   mkupdate <out.pkg> <version> -pack name=file [name=file ...]
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <errno.h>

#define AIUP_MAGIC 0x50554941u
#define AIPK_MAGIC 0x4B504941u
#define AIUP_VER_LEN 32

static uint32_t crc32(const uint8_t *data, size_t len) {
    uint32_t crc = 0xFFFFFFFFu;
    for (size_t i = 0; i < len; i++) {
        crc ^= data[i];
        for (int b = 0; b < 8; b++)
            crc = (crc >> 1) ^ (0xEDB88320u & (uint32_t)-(int)(crc & 1));
    }
    return ~crc;
}

static void *xmalloc(size_t n) {
    void *p = calloc(1, n);
    if (!p) { fprintf(stderr, "oom\n"); exit(1); }
    return p;
}

static int write_pkg(const char *out, const char *ver,
                     const uint8_t *pay, uint32_t pay_len) {
    uint8_t hdr[4 + AIUP_VER_LEN + 8];
    memset(hdr, 0, sizeof(hdr));
    uint32_t magic = AIUP_MAGIC;
    memcpy(hdr, &magic, 4);
    size_t vl = strlen(ver);
    if (vl > AIUP_VER_LEN - 1) vl = AIUP_VER_LEN - 1;
    memcpy(hdr + 4, ver, vl);
    uint32_t c = crc32(pay, pay_len);
    memcpy(hdr + 4 + AIUP_VER_LEN, &c, 4);
    memcpy(hdr + 4 + AIUP_VER_LEN + 4, &pay_len, 4);

    FILE *f = fopen(out, "wb");
    if (!f) { perror(out); return 1; }
    fwrite(hdr, 1, sizeof(hdr), f);
    fwrite(pay, 1, pay_len, f);
    fclose(f);
    printf("mkupdate: %s ver=%s payload=%u crc=0x%08x\n",
           out, ver, pay_len, c);
    return 0;
}

int main(int argc, char **argv) {
    if (argc < 4) {
        fprintf(stderr,
                "Usage:\n"
                "  %s <out.pkg> <version> <payload-file>\n"
                "  %s <out.pkg> <version> -pack name=file ...\n",
                argv[0], argv[0]);
        return 1;
    }
    const char *out = argv[1];
    const char *ver = argv[2];

    if (strcmp(argv[3], "-pack") == 0) {
        /* Build AIPK in memory (max ~64k) */
        size_t cap = 65536;
        uint8_t *buf = xmalloc(cap);
        uint32_t magic = AIPK_MAGIC;
        memcpy(buf, &magic, 4);
        uint32_t count = 0;
        size_t off = 8; /* leave room for count */
        for (int i = 4; i < argc; i++) {
            char *spec = argv[i];
            char *eq = strchr(spec, '=');
            if (!eq) continue;
            *eq = 0;
            const char *name = spec;
            const char *path = eq + 1;
            FILE *f = fopen(path, "rb");
            if (!f) { perror(path); continue; }
            fseek(f, 0, SEEK_END);
            long sz = ftell(f);
            fseek(f, 0, SEEK_SET);
            if (sz < 0) sz = 0;
            if ((size_t)sz > 32768) sz = 32768;
            uint8_t *data = xmalloc((size_t)sz);
            size_t rd = fread(data, 1, (size_t)sz, f);
            fclose(f);
            uint16_t nlen = (uint16_t)strlen(name);
            if (off + 2 + nlen + 4 + rd > cap) {
                fprintf(stderr, "pack overflow\n");
                free(data);
                break;
            }
            buf[off++] = (uint8_t)(nlen & 0xff);
            buf[off++] = (uint8_t)((nlen >> 8) & 0xff);
            memcpy(buf + off, name, nlen);
            off += nlen;
            uint32_t dlen = (uint32_t)rd;
            buf[off++] = (uint8_t)(dlen & 0xff);
            buf[off++] = (uint8_t)((dlen >> 8) & 0xff);
            buf[off++] = (uint8_t)((dlen >> 16) & 0xff);
            buf[off++] = (uint8_t)((dlen >> 24) & 0xff);
            memcpy(buf + off, data, rd);
            off += rd;
            free(data);
            count++;
            printf("  + %s (%zu)\n", name, rd);
        }
        memcpy(buf + 4, &count, 4);
        int rc = write_pkg(out, ver, buf, (uint32_t)off);
        free(buf);
        return rc;
    }

    /* single file payload */
    FILE *f = fopen(argv[3], "rb");
    if (!f) { perror(argv[3]); return 1; }
    fseek(f, 0, SEEK_END);
    long sz = ftell(f);
    fseek(f, 0, SEEK_SET);
    if (sz < 0) sz = 0;
    uint8_t *pay = xmalloc((size_t)sz);
    size_t rd = fread(pay, 1, (size_t)sz, f);
    fclose(f);
    int rc = write_pkg(out, ver, pay, (uint32_t)rd);
    free(pay);
    return rc;
}
