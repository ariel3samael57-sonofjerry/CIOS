/*
 * mkupdate — create AIUP packages with optional AIPK multi-file payload
 *
 *   mkupdate <out.pkg> <version> <payload-file>
 *   mkupdate <out.pkg> <version> -pack name=file [name=file ...]
 */
#include "update_sig.h"
#include "monocypher-ed25519.h"
#include "monocypher.h"

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <errno.h>

#define AIUP_MAGIC 0x50554941u
#define AIPK_MAGIC 0x4B504941u
#define AIUP_VER_LEN 32

/* M9 #211: signed repository index (repo.idx, see docs/DEPLOY.md).
 * The index is the payload of a normal signed AIUP package, so the
 * existing verifier (tools/verify-update, kernel/update_sig_verify)
 * checks its CRC and Ed25519 signature. Index body layout, all
 * integers little-endian like AIUP:
 *   magic 'RIDX' u32 | count u32 | repeated entries:
 *   name_len u16 | name bytes | file size u32 | digest[32]
 * The digest is BLAKE2b-256: the tree has no SHA-256 implementation
 * (the #210 doc says SHA-256; BLAKE2b-256 is the strong hash the
 * bundled Monocypher provides, at the same 32-byte length). */
#define RIDX_MAGIC 0x58444952u /* 'RIDX' little-endian */
#define RIDX_DIGEST_LEN 32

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

struct index_entry {
    const char *name;
    uint32_t size;
    uint8_t digest[RIDX_DIGEST_LEN];
};

/* Hash one file (streamed, 8 KiB chunks) into entry->digest/size.
   Returns 0 ok, -1 on any read error. */
static int hash_file(const char *path, struct index_entry *e) {
    FILE *f = fopen(path, "rb");
    if (!f) { perror(path); return -1; }
    crypto_blake2b_ctx ctx;
    crypto_blake2b_init(&ctx, RIDX_DIGEST_LEN);
    uint8_t buf[8192];
    uint32_t total = 0;
    size_t n;
    while ((n = fread(buf, 1, sizeof(buf), f)) > 0) {
        crypto_blake2b_update(&ctx, buf, n);
        total += (uint32_t)n;
    }
    int bad = ferror(f);
    fclose(f);
    if (bad) {
        fprintf(stderr, "mkupdate: error reading %s\n", path);
        return -1;
    }
    crypto_blake2b_final(&ctx, e->digest);
    e->size = total;
    e->name = path;
    return 0;
}

static void put_u16(uint8_t *p, uint16_t v) { memcpy(p, &v, 2); }
static void put_u32(uint8_t *p, uint32_t v) { memcpy(p, &v, 4); }

/* Build the signed index for files[0..nfiles) and write it as <out>.
   Unreadable files are skipped with a warning; at least one entry
   is required. Returns 0 ok, 1 on failure. */
static int write_index(const char *out, const char *ver,
                       char **files, int nfiles,
                       const uint8_t secret[UPDATE_SECRET_LEN]) {
    struct index_entry *entries = xmalloc(sizeof(*entries) * (size_t)nfiles);
    uint32_t count = 0;
    size_t body_len = 8; /* RIDX magic + count */
    for (int i = 0; i < nfiles; i++) {
        size_t nl = strlen(files[i]);
        if (nl == 0 || nl > 0xffff) {
            fprintf(stderr, "mkupdate: bad index name %s\n", files[i]);
            continue;
        }
        if (hash_file(files[i], &entries[count]) != 0) continue;
        body_len += 2 + nl + 4 + RIDX_DIGEST_LEN;
        count++;
    }
    if (count == 0) {
        fprintf(stderr, "mkupdate: no readable files for index\n");
        free(entries);
        return 1;
    }
    uint8_t *body = xmalloc(body_len);
    put_u32(body, RIDX_MAGIC);
    put_u32(body + 4, count);
    size_t off = 8;
    for (uint32_t i = 0; i < count; i++) {
        uint16_t nl = (uint16_t)strlen(entries[i].name);
        put_u16(body + off, nl); off += 2;
        memcpy(body + off, entries[i].name, nl); off += nl;
        put_u32(body + off, entries[i].size); off += 4;
        memcpy(body + off, entries[i].digest, RIDX_DIGEST_LEN);
        off += RIDX_DIGEST_LEN;
    }
    int rc = write_pkg(out, ver, body, (uint32_t)body_len, secret);
    if (rc == 0)
        printf("mkupdate: %s ver=%s index entries=%u ed25519\n",
               out, ver, count);
    free(body);
    free(entries);
    return rc;
}

int main(int argc, char **argv) {
    /* M9 #211: mkupdate --index [--key private.key] <out.idx> <version> <file>... */
    if (argc >= 2 && strcmp(argv[1], "--index") == 0) {
        const char *key_path = getenv("CIOS_UPDATE_KEY");
        if (!key_path || !key_path[0])
            key_path = "build/keys/update.key";
        int arg0 = 2;
        if (argc >= 4 && strcmp(argv[2], "--key") == 0) {
            key_path = argv[3];
            arg0 = 4;
        }
        if (argc - arg0 < 3) {
            fprintf(stderr,
                    "Usage: %s --index [--key private.key] <out.idx> <version> <file>...\n",
                    argv[0]);
            return 1;
        }
        uint8_t secret[UPDATE_SECRET_LEN];
        if (load_secret(key_path, secret) != 0) return 1;
        int rc = write_index(argv[arg0], argv[arg0 + 1],
                             argv + arg0 + 2, argc - arg0 - 2, secret);
        memset(secret, 0, sizeof(secret));
        return rc;
    }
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
                "  %s --index [--key private.key] <out.idx> <version> <file>...\n"
                "    --index writes a signed repository index (RIDX): one\n"
                "    BLAKE2b-256 digest per file, Ed25519-signed as an AIUP\n"
                "    package so verify-update can check it.\n"
                "The private key is a %d-byte Ed25519 secret (see tools/cios-keygen).\n"
                "CIOS_UPDATE_KEY selects it when --key is omitted.\n",
                argv[0], argv[0], argv[0], UPDATE_SECRET_LEN);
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
