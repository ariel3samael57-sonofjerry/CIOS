#pragma once
#include <stdint.h>

/* CIOS update package (on-disk / in-VFS)
 *   magic[4]  = 'A','I','U','P'
 *   version   = 32-byte ASCII, NUL-padded
 *   crc32     = CRC-32 of payload only
 *   size      = payload bytes
 *   payload[] = AIPK archive or opaque blob
 *   trailer   = AISG | alg | Ed25519 signature (update_sig.h)
 * The signature covers the header and payload. The secret key is not in this tree.
 */
#define AIUP_MAGIC 0x50554941u /* 'AIUP' LE */
#define AIUP_VER_LEN 32

struct aiup_header {
    uint32_t magic;
    char     version[AIUP_VER_LEN];
    uint32_t crc32;
    uint32_t size;
} __attribute__((packed));

/* AIPK — multi-file payload inside AIUP
 *   magic 'AIPK' | count u32 | repeated:
 *     name_len u16 | name[name_len] | data_len u32 | data[data_len]
 */
#define AIPK_MAGIC 0x4B504941u /* 'AIPK' LE */

#define EVOLVE_SLOT_A "slot_a.pkg"
#define EVOLVE_SLOT_B "slot_b.pkg"
#define EVOLVE_IMG_A  "boot/slot_a.img"
#define EVOLVE_IMG_B  "boot/slot_b.img"
#define EVOLVE_ACTIVE "slot_active"
#define EVOLVE_PENDING "slot_pending"
#define EVOLVE_BOOTPREF "boot/active_slot"

#define BOOT_SLOT_A "boot/slot_a.img"
#define BOOT_SLOT_B "boot/slot_b.img"
#define BOOT_ACTIVE "boot/active"
#define BOOT_PENDING "boot/pending"

void evolve_init(void);
void evolve_report(void);

uint32_t evolve_crc32(const void *data, uint32_t len);
int evolve_verify(const void *pkg, uint32_t len);
int evolve_stage(const void *pkg, uint32_t len);
int evolve_commit(void);
int evolve_rollback(void);
int evolve_active_info(char *ver_out, int ver_max, uint32_t *crc_out, uint32_t *size_out);

int evolve_udp_fetch(uint32_t dst_ip, uint16_t port, void *buf, uint32_t max);
int evolve_tftp_fetch(uint32_t host_ip, const char *filename, void *buf, uint32_t max);
int evolve_fetch_auto(void);
int evolve_apply_path(const char *path);

/* 0.36: extract AIPK payload files into VFS; stage package */
int evolve_install(const void *pkg, uint32_t len);
int evolve_install_path(const char *path);

/* Kernel A/B boot slots (images in VFS/AIFS) */
void evolve_boot_report(void);
int  evolve_boot_stage(const void *img, uint32_t len);
int  evolve_boot_commit(void);
int  evolve_boot_rollback(void);
char evolve_boot_active(void);

void evolve_boot_set_active(char slot);

/* Phase Y secure evolve */
void evolve_set_secure(int on);
int  evolve_is_secure(void);
int  evolve_verify_signed(const void *pkg, uint32_t len);

