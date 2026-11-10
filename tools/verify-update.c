/* Host check using the same update_sig_verify the kernel links. */
#include "update_sig.h"

#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>

static uint8_t *read_file(const char *path, size_t *out_len) {
    FILE *f = fopen(path, "rb");
    if (!f) {
        perror(path);
        return NULL;
    }
    if (fseek(f, 0, SEEK_END) != 0) {
        perror(path);
        fclose(f);
        return NULL;
    }
    long sz = ftell(f);
    if (sz < 0) {
        perror(path);
        fclose(f);
        return NULL;
    }
    if (fseek(f, 0, SEEK_SET) != 0) {
        perror(path);
        fclose(f);
        return NULL;
    }
    uint8_t *buf = (uint8_t *)malloc((size_t)sz + 1);
    if (!buf) {
        fprintf(stderr, "oom\n");
        fclose(f);
        return NULL;
    }
    size_t n = fread(buf, 1, (size_t)sz, f);
    fclose(f);
    if (n != (size_t)sz) {
        fprintf(stderr, "%s: short read\n", path);
        free(buf);
        return NULL;
    }
    *out_len = n;
    return buf;
}

int main(int argc, char **argv) {
    if (argc != 3) {
        fprintf(stderr, "Usage: %s <package> <public-key>\n", argv[0]);
        return 2;
    }
    size_t pkg_len = 0, pub_len = 0;
    uint8_t *pkg = read_file(argv[1], &pkg_len);
    uint8_t *pub = read_file(argv[2], &pub_len);
    if (!pkg || !pub) {
        free(pkg);
        free(pub);
        return 2;
    }
    if (pub_len != UPDATE_PUB_LEN) {
        fprintf(stderr, "%s: public key must be %d bytes\n", argv[2], UPDATE_PUB_LEN);
        free(pkg);
        free(pub);
        return 2;
    }
    if (pkg_len > 0xffffffffu) {
        fprintf(stderr, "package too large\n");
        free(pkg);
        free(pub);
        return 2;
    }
    int rc = update_sig_verify(pkg, (uint32_t)pkg_len, pub);
    free(pkg);
    free(pub);
    if (rc != 0) {
        fprintf(stderr, "verify-update: reject %s\n", argv[1]);
        return 1;
    }
    printf("verify-update: ok %s\n", argv[1]);
    return 0;
}
