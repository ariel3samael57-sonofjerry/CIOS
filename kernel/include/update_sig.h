#pragma once
#include <stdint.h>

/*
 * Trailer after an AIUP header and payload.
 * The Ed25519 signature covers every byte of the header and payload,
 * and nothing else. The private key is not part of the kernel image.
 */
#define AISG_MAGIC 0x47534941u /* 'AISG' little-endian */
#define UPDATE_ALG_ED25519 1u
#define UPDATE_SIG_LEN 64
#define UPDATE_PUB_LEN 32
#define UPDATE_SECRET_LEN 64

struct update_trailer {
    uint32_t magic;
    uint32_t alg;
    uint8_t  sig[UPDATE_SIG_LEN];
} __attribute__((packed));

/* 0 when the payload CRC and the Ed25519 signature are both valid. */
int update_sig_verify(const void *pkg, uint32_t len, const uint8_t pub[UPDATE_PUB_LEN]);
