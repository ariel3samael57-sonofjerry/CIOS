/*
 * Generate an Ed25519 update key pair.
 * The private key is 64 bytes (Monocypher secret key). The public key is 32 bytes.
 * Neither file is written into the source tree by the default Makefile path.
 */
#include "update_sig.h"
#include "monocypher-ed25519.h"

#include <errno.h>
#include <fcntl.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/random.h>
#include <sys/stat.h>
#include <unistd.h>

static void wipe(void *p, size_t n) {
    volatile uint8_t *v = (volatile uint8_t *)p;
    for (size_t i = 0; i < n; i++)
        v[i] = 0;
}

static int write_exact(const char *path, const void *buf, size_t n, mode_t mode) {
    int fd = open(path, O_WRONLY | O_CREAT | O_TRUNC, mode);
    if (fd < 0) {
        perror(path);
        return -1;
    }
    const uint8_t *p = (const uint8_t *)buf;
    size_t off = 0;
    while (off < n) {
        ssize_t w = write(fd, p + off, n - off);
        if (w < 0) {
            perror(path);
            close(fd);
            return -1;
        }
        off += (size_t)w;
    }
    if (fsync(fd) != 0) {
        perror(path);
        close(fd);
        return -1;
    }
    close(fd);
    return 0;
}

int main(int argc, char **argv) {
    if (argc != 3) {
        fprintf(stderr, "Usage: %s <private-key> <public-key>\n", argv[0]);
        return 1;
    }

    uint8_t seed[32];
    uint8_t secret[UPDATE_SECRET_LEN];
    uint8_t pub[UPDATE_PUB_LEN];
    size_t got = 0;
    while (got < sizeof(seed)) {
        ssize_t r = getrandom(seed + got, sizeof(seed) - got, 0);
        if (r < 0) {
            if (errno == EINTR)
                continue;
            perror("getrandom");
            wipe(seed, sizeof(seed));
            return 1;
        }
        got += (size_t)r;
    }

    crypto_ed25519_key_pair(secret, pub, seed);
    wipe(seed, sizeof(seed));

    if (write_exact(argv[1], secret, sizeof(secret), 0600) != 0) {
        wipe(secret, sizeof(secret));
        wipe(pub, sizeof(pub));
        return 1;
    }
    if (write_exact(argv[2], pub, sizeof(pub), 0644) != 0) {
        wipe(secret, sizeof(secret));
        wipe(pub, sizeof(pub));
        return 1;
    }
    wipe(secret, sizeof(secret));
    printf("cios-keygen: wrote %s (private, mode 0600) and %s (public)\n",
           argv[1], argv[2]);
    return 0;
}
