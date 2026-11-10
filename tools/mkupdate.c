/*
 * mkupdate — create AIUP packages with optional AIPK multi-file payload
 *
 *   mkupdate <out.pkg> <version> <payload-file>
 *   mkupdate <out.pkg> <version> -pack name=file [name=file ...]
 */
#include "update_sig.h"
#include "monocypher-ed25519.h"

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

static int load_secret(const char *path, uint8_t secret[UPDATE_SECRET_LEN]) {
    FILE *f = fopen(path, "rb");
    if (!f) {
        fprintf(stderr, "mkupdate: cannot open signing key %s (%s)\n",
                path, strerror(errno));
        return -1;
    }
    size_t n = fread(secret, 1, UPDATE_SECRET_LEN, f);
    int extra = fgetc(f);
    fclose(f);
    if (n != UPDATE_SECRET_LEN || extra != EOF) {
        fprintf(stderr, "mkupdate: %s must be a %d-byte Ed25519 secret key\n",
                path, UPDATE_SECRET_LEN);
        return -1;
    }
    return 0;
}

static int write_pkg(const char *out, const char *ver,
                     const uint8_t *pay, uint32_t pay_len,
                     const uint8_t secret[UPDATE_SECRET_LEN]) {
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

    size_t body = sizeof(hdr) + pay_len;
    uint8_t *msg = xmalloc(body);
    memcpy(msg, hdr, sizeof(hdr));
    memcpy(msg + sizeof(hdr), pay, pay_len);

    struct update_trailer tr;
    memset(&tr, 0, sizeof(tr));
    tr.magic = AISG_MAGIC;
    tr.alg = UPDATE_ALG_ED25519;
    crypto_ed25519_sign(tr.sig, secret, msg, body);

    FILE *f = fopen(out, "wb");
    if (!f) { perror(out); free(msg); return 1; }
    if (fwrite(msg, 1, body, f) != body ||
        fwrite(&tr, 1, sizeof(tr), f) != sizeof(tr)) {
        fprintf(stderr, "mkupdate: short write\n");
        fclose(f);
        free(msg);
        return 1;
    }
    fclose(f);
    free(msg);
    printf("mkupdate: %s ver=%s payload=%u crc=0x%08x ed25519\n",
           out, ver, pay_len, c);
    return 0;
}

int main(int argc, char **argv) {
    const char *key_path = getenv("CIOS_UPDATE_KEY");
    if (!key_path || !key_path[0])
        key_path = "build/keys/update.key";
    int arg0 = 1;
    if (argc >= 3 && strcmp(argv[1], "--key") == 0) {
        key_path = argv[2];
        arg0 = 3;
    }
    if (argc - arg0 < 3) {
        fprintf(stderr,
                "Usage:\n"
                "  %s [--key private.key] <out.pkg> <version> <payload-file>\n"
                "  %s [--key private.key] <out.pkg> <version> -pack name=file ...\n"
                "The private key is a %d-byte Ed25519 secret (see tools/cios-keygen).\n"
                "CIOS_UPDATE_KEY selects it when --key is omitted.\n",
                argv[0], argv[0], UPDATE_SECRET_LEN);
        return 1;
    }
    uint8_t secret[UPDATE_SECRET_LEN];
    if (load_secret(key_path, secret) != 0)
        return 1;

    const char *out = argv[arg0];
    const char *ver = argv[arg0 + 1];
    char **rest = argv + arg0 + 2;
    int nrest = argc - arg0 - 2;

    if (nrest >= 1 && strcmp(rest[0], "-pack") == 0) {
        /* Build AIPK in memory (max ~64k) */
        size_t cap = 65536;
        uint8_t *buf = xmalloc(cap);
        uint32_t magic = AIPK_MAGIC;
        memcpy(buf, &magic, 4);
        uint32_t count = 0;
        size_t off = 8; /* leave room for count */
        for (int i = 1; i < nrest; i++) {
            char *spec = rest[i];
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
        int rc = write_pkg(out, ver, buf, (uint32_t)off, secret);
        free(buf);
        memset(secret, 0, sizeof(secret));
        return rc;
    }

    if (nrest < 1) {
        fprintf(stderr, "mkupdate: missing payload file\n");
        memset(secret, 0, sizeof(secret));
        return 1;
    }

    /* single file payload */
    FILE *f = fopen(rest[0], "rb");
    if (!f) { perror(rest[0]); memset(secret, 0, sizeof(secret)); return 1; }
    fseek(f, 0, SEEK_END);
    long sz = ftell(f);
    fseek(f, 0, SEEK_SET);
    if (sz < 0) sz = 0;
    uint8_t *pay = xmalloc((size_t)sz);
    size_t rd = fread(pay, 1, (size_t)sz, f);
    fclose(f);
    int rc = write_pkg(out, ver, pay, (uint32_t)rd, secret);
    free(pay);
    memset(secret, 0, sizeof(secret));
    return rc;
}
