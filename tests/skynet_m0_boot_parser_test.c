/* SPDX-License-Identifier: MIT */
/*
 * Unit test for the Skynet M0 boot parser.
 * This test verifies that a minimal valid boot image is parsed
 * without errors and yields the expected entry point.
 */

#include <assert.h>
#include <stddef.h>
#include <stdint.h>

/* Forward declaration of the parser function.
 * The actual implementation resides in src/boot_parser.c.
 */
int parse_boot_image(const uint8_t *data, size_t len, uint32_t *entry_point);

/* Minimal valid boot image for Skynet M0.
 * The format is fictitious and serves only for test purposes.
 * It consists of a 4‑byte magic, a 4‑byte entry point, and a checksum.
 */
static const uint8_t valid_boot_image[] = {
    0x53, 0x4B, 0x59, 0x4D,   /* "SKYM" magic */
    0x00, 0x10, 0x00, 0x00,   /* entry point = 0x00100000 */
    0xA5, 0x5A, 0xA5, 0x5A    /* dummy checksum */
};

int main(void)
{
    uint32_t entry = 0;
    int ret = parse_boot_image(valid_boot_image,
                               sizeof(valid_boot_image),
                               &entry);
    /* The parser should return 0 on success. */
    assert(ret == 0);
    /* The entry point extracted must match the value in the image. */
    assert(entry == 0x00100000u);

    return 0;
}

/* End of file */
