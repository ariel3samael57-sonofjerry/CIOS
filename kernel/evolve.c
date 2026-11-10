#include "include/evolve.h"
#include "include/observe.h"
#include "include/vfs.h"
#include "include/diskfs.h"
#include "include/block.h"
#include "include/udp.h"
#include "include/tftp.h"
#include "include/net.h"
#include "include/arch_hal.h"
#include "include/ipv4.h"
#include "include/proc.h"
#include <stdint.h>

#if defined(__x86_64__) || defined(__amd64__)
#include "include/kernel.h"
#define EW(s) console_write(s)
#define ED(v) console_write_dec(v)
#define EH(v) console_write_hex(v)
#else
#define EW(s) arch_write(s)
static void ed(uint64_t v) {
    char b[24]; int i = 0;
    if (!v) { arch_write("0"); return; }
    while (v) { b[i++] = '0' + (v % 10); v /= 10; }
    while (i--) { char c[2] = { b[i], 0 }; arch_write(c); }
}
#define ED(v) ed(v)
static void eh(uint64_t v) {
    const char *h = "0123456789abcdef";
    char b[19]; b[0]='0'; b[1]='x';
    for (int i = 0; i < 16; i++) b[2+i] = h[(v >> (60 - i*4)) & 0xf];
    b[18] = 0; arch_write(b);
}
#define EH(v) eh(v)
#endif

static char active_slot = 'A';
static char pending_slot = 0;
static char active_ver[AIUP_VER_LEN];
static uint32_t active_crc;
static uint32_t active_size;
static int initialized;
static char boot_active = 'A';
static char boot_pending = 0;
static int secure_mode = 1;
static uint8_t evolve_key[16] = {
    'C','I','O','S','-','S','E','C',
    'R','E','T','-','K','E','Y','!'
};
static int key_len = 16;

/* CRC-32/IEEE */
uint32_t evolve_crc32(const void *data, uint32_t len) {
    const uint8_t *p = (const uint8_t *)data;
    uint32_t crc = 0xFFFFFFFFu;
    for (uint32_t i = 0; i < len; i++) {
        crc ^= p[i];
        for (int b = 0; b < 8; b++)
            crc = (crc >> 1) ^ (0xEDB88320u & (-(int)(crc & 1)));
    }
    return ~crc;
}

void evolve_set_secure(int on) { secure_mode = on ? 1 : 0; }
int evolve_is_secure(void) { return secure_mode; }
void evolve_set_key(const uint8_t *key, int len) {
    if (!key || len <= 0) return;
    if (len > 16) len = 16;
    for (int i = 0; i < len; i++) evolve_key[i] = key[i];
    key_len = len;
}
uint32_t evolve_mac(const void *payload, uint32_t len) {
    /* keyed CRC: crc32(key || payload) */
    uint8_t tmp[16 + 2048];
    uint32_t n = len;
    if (n > 2048) n = 2048;
    for (int i = 0; i < key_len; i++) tmp[i] = evolve_key[i];
    const uint8_t *p = (const uint8_t *)payload;
    for (uint32_t i = 0; i < n; i++) tmp[key_len + i] = p[i];
    return evolve_crc32(tmp, (uint32_t)key_len + n);
}

int evolve_verify(const void *pkg, uint32_t len) {
    if (!pkg || len < sizeof(struct aiup_header))
        return -1;
    const struct aiup_header *h = (const struct aiup_header *)pkg;
    if (h->magic != AIUP_MAGIC)
        return -1;
    if (h->size > len - sizeof(struct aiup_header))
        return -1;
    if (sizeof(struct aiup_header) + h->size > len)
        return -1;
    const uint8_t *payload = (const uint8_t *)pkg + sizeof(struct aiup_header);
    uint32_t c = evolve_crc32(payload, h->size);
    if (c != h->crc32)
        return -1;
    return 0;
}

int evolve_verify_signed(const void *pkg, uint32_t len) {
    if (evolve_verify(pkg, len) < 0) return -1;
    const struct aiup_header *h = (const struct aiup_header *)pkg;
    const uint8_t *payload = (const uint8_t *)pkg + sizeof(struct aiup_header);
    uint32_t need = (uint32_t)sizeof(struct aiup_header) + h->size + 4;
    if (len < need) return -1; /* missing MAC trailer */
    uint32_t mac = evolve_mac(payload, h->size);
    const uint8_t *tr = payload + h->size;
    uint32_t got = ((uint32_t)tr[0]) | ((uint32_t)tr[1] << 8) |
                   ((uint32_t)tr[2] << 16) | ((uint32_t)tr[3] << 24);
    if (mac != got) return -1;
    return 0;
}

static void set_active_marker(char slot) {
    char buf[4];
    buf[0] = slot;
    buf[1] = '\n';
    buf[2] = 0;
    vfs_write(EVOLVE_ACTIVE, buf, 2);
    vfs_write(EVOLVE_BOOTPREF, buf, 2);
    active_slot = slot;
}

static char other_slot(char s) {
    return (s == 'A') ? 'B' : 'A';
}

static const char *slot_name(char s) {
    return (s == 'A') ? EVOLVE_SLOT_A : EVOLVE_SLOT_B;
}
static const char *img_name(char s) {
    return (s == 'A') ? EVOLVE_IMG_A : EVOLVE_IMG_B;
}

void evolve_init(void) {
    initialized = 1;
    active_slot = 'A';
    pending_slot = 0;
    boot_active = 'A';
    boot_pending = 0;
    active_ver[0] = 0;
    active_crc = 0;
    active_size = 0;

    char buf[8];
    if (vfs_read(EVOLVE_ACTIVE, buf, sizeof(buf)) > 0) {
        if (buf[0] == 'A' || buf[0] == 'B')
            active_slot = buf[0];
    } else {
        set_active_marker('A');
    }

    /* Load active package metadata if present */
    static uint8_t pkg[8192];
    int n = vfs_read_raw(slot_name(active_slot), pkg, sizeof(pkg));
    if (n >= (int)sizeof(struct aiup_header) && evolve_verify(pkg, (uint32_t)n) == 0) {
        const struct aiup_header *h = (const struct aiup_header *)pkg;
        for (int i = 0; i < AIUP_VER_LEN; i++)
            active_ver[i] = h->version[i];
        active_crc = h->crc32;
        active_size = h->size;
    }

    /* Pending marker */
    if (vfs_read(EVOLVE_PENDING, buf, sizeof(buf)) > 0) {
        if (buf[0] == 'A' || buf[0] == 'B')
            pending_slot = buf[0];
    }
    {
        char b[8];
        if (vfs_read(BOOT_ACTIVE, b, sizeof(b)) > 0) {
            if (b[0] == 'A' || b[0] == 'B')
                boot_active = b[0];
        }
        if (vfs_read(BOOT_PENDING, b, sizeof(b)) > 0) {
            if (b[0] == 'A' || b[0] == 'B')
                boot_pending = b[0];
        }
    }
}

void evolve_report(void) {
    EW("CIOS evolution (Phase E)\n");
    EW("  loop: observe → propose → patch → build → test → release\n");
    EW("  active slot: ");
    char s[2] = { active_slot, 0 };
    EW(s);
    EW("\n");
    if (active_ver[0]) {
        EW("  active version: ");
        EW(active_ver);
        EW("\n  active crc32: ");
        EH(active_crc);
        EW(" size=");
        ED(active_size);
        EW("\n");
    } else {
        EW("  active package: (none)\n");
    }
    if (pending_slot) {
        EW("  pending slot: ");
        char p[2] = { pending_slot, 0 };
        EW(p);
        EW(" (commit or rollback)\n");
    } else {
        EW("  pending: none\n");
    }
    EW("  boot images: ");
    EW(EVOLVE_IMG_A);
    EW(" | ");
    EW(EVOLVE_IMG_B);
    EW("\n");
    EW("  cmds: evolve | evolve status | evolve apply <path>\n");
    EW("        evolve commit | evolve rollback | evolve fetch\n");
}

int evolve_stage(const void *pkg, uint32_t len) {
#if defined(__x86_64__) || defined(__amd64__)
    if (secure_mode && !proc_has_cap(CAP_EVOLVE) && !proc_has_cap(CAP_ADMIN)) {
        EW("evolve: CAP_EVOLVE required\n");
        return -1;
    }
    if (secure_mode) {
        if (evolve_verify_signed(pkg, len) < 0) {
            EW("evolve: signed verify failed\n");
            return -1;
        }
    } else
#endif
    if (evolve_verify(pkg, len) < 0) {
        EW("evolve: verify failed\n");
        return -1;
    }
    char target = other_slot(active_slot);
    const char *name = slot_name(target);

    /* Store into VFS as binary blob */
    if (vfs_put_blob(name, (const uint8_t *)pkg, len) < 0) {
        EW("evolve: VFS stage failed\n");
        return -1;
    }

    char pbuf[4];
    pbuf[0] = target;
    pbuf[1] = '\n';
    pbuf[2] = 0;
    vfs_write(EVOLVE_PENDING, pbuf, 2);
    /* N4: also stage boot image path in VFS (payload package doubles as staged image) */
    if (vfs_put_blob(img_name(target), (const uint8_t *)pkg, len) == 0) {
        EW("evolve: staged boot image ");
        EW(img_name(target));
        EW("\n");
    }
    pending_slot = target;
    observe_post(OBS_KIND_EVOLVE, (uint32_t)target, len, 0);

    /* Persist to disk if block device available */
    if (block_get()) {
        diskfs_sync();
    }

    const struct aiup_header *h = (const struct aiup_header *)pkg;
    EW("evolve: staged → slot ");
    char s[2] = { target, 0 };
    EW(s);
    EW(" ver=");
    EW(h->version);
    EW(" crc=");
    EH(h->crc32);
    EW("\n");
    return 0;
}

int evolve_commit(void) {
#if defined(__x86_64__) || defined(__amd64__)
    if (secure_mode && !proc_has_cap(CAP_EVOLVE) && !proc_has_cap(CAP_ADMIN)) {
        EW("evolve: CAP_EVOLVE required\n");
        return -1;
    }
#endif
    if (!pending_slot) {
        EW("evolve: nothing pending\n");
        return -1;
    }
    set_active_marker(pending_slot);
    active_slot = pending_slot;
    pending_slot = 0;
    vfs_write(EVOLVE_PENDING, "", 0);

    static uint8_t pkg[8192];
    int n = vfs_read_raw(slot_name(active_slot), pkg, sizeof(pkg));
    if (n > 0 && evolve_verify(pkg, (uint32_t)n) == 0) {
        const struct aiup_header *h = (const struct aiup_header *)pkg;
        for (int i = 0; i < AIUP_VER_LEN; i++)
            active_ver[i] = h->version[i];
        active_crc = h->crc32;
        active_size = h->size;
    }
    if (block_get())
        diskfs_sync();
    EW("evolve: committed slot ");
    char s[2] = { active_slot, 0 };
    EW(s);
    EW("\n");
    return 0;
}

int evolve_rollback(void) {
    char prev = other_slot(active_slot);
    /* Prefer rolling to the non-active slot if it has a valid package */
    static uint8_t pkg[8192];
    int n = vfs_read_raw(slot_name(prev), pkg, sizeof(pkg));
    if (n < (int)sizeof(struct aiup_header) || evolve_verify(pkg, (uint32_t)n) < 0) {
        EW("evolve: no valid package in alternate slot\n");
        return -1;
    }
    set_active_marker(prev);
    active_slot = prev;
    pending_slot = 0;
    vfs_write(EVOLVE_PENDING, "", 0);
    const struct aiup_header *h = (const struct aiup_header *)pkg;
    for (int i = 0; i < AIUP_VER_LEN; i++)
        active_ver[i] = h->version[i];
    active_crc = h->crc32;
    active_size = h->size;
    if (block_get())
        diskfs_sync();
    EW("evolve: rolled back to slot ");
    char s[2] = { active_slot, 0 };
    EW(s);
    EW(" ver=");
    EW(active_ver);
    EW("\n");
    return 0;
}

int evolve_active_info(char *ver_out, int ver_max, uint32_t *crc_out, uint32_t *size_out) {
    if (ver_out && ver_max > 0) {
        int i = 0;
        while (i < ver_max - 1 && active_ver[i]) {
            ver_out[i] = active_ver[i];
            i++;
        }
        ver_out[i] = 0;
    }
    if (crc_out) *crc_out = active_crc;
    if (size_out) *size_out = active_size;
    return active_ver[0] ? 0 : -1;
}

int evolve_apply_path(const char *path) {
    static uint8_t pkg[8192];
    int n = vfs_read_raw(path, pkg, sizeof(pkg));
    if (n < 0) {
        EW("evolve: cannot read ");
        EW(path ? path : "?");
        EW("\n");
        return -1;
    }
    EW("evolve: apply ");
    EW(path);
    EW(" (");
    ED((uint64_t)(uint32_t)n);
    EW(" bytes)\n");
    return evolve_stage(pkg, (uint32_t)n);
}

int evolve_udp_fetch(uint32_t dst_ip, uint16_t port, void *buf, uint32_t max) {
    if (!net_present() || !buf || max < 64)
        return -1;
    /* Request packet */
    const char *req = "CIOS-EVOLVE-GET";
    uint16_t local = 40000;
    if (udp_send(local, dst_ip, port, req, 14) < 0) {
        EW("evolve: udp send failed\n");
        return -1;
    }
    /* Poll for response */
    uint32_t src = 0;
    uint16_t sport = 0;
    for (int attempt = 0; attempt < 40; attempt++) {
        for (volatile int s = 0; s < 80000; s++)
            ;
        int n = udp_recv(local, &src, &sport, buf, max);
        if (n > 0) {
            EW("evolve: fetched ");
            ED((uint64_t)(uint32_t)n);
            EW(" bytes via UDP\n");
            return n;
        }
    }
    EW("evolve: UDP fetch timeout\n");
    return -1;
}


int evolve_tftp_fetch(uint32_t host_ip, const char *filename, void *buf, uint32_t max) {
    if (!filename) filename = "update.pkg";
    int n = tftp_get(host_ip, filename, buf, max);
    if (n < 0)
        return -1;
    EW("evolve: TFTP fetched ");
    ED((uint64_t)(uint32_t)n);
    EW(" bytes\n");
    return n;
}

int evolve_fetch_auto(void) {
    static uint8_t buf[8192];
    /* QEMU user-net host */
    uint32_t host = (10u << 24) | (0u << 16) | (2u << 8) | 2u;
    int n = evolve_tftp_fetch(host, "update.pkg", buf, sizeof(buf));
    if (n < 0) {
        EW("evolve: TFTP failed, trying VFS update.pkg\n");
        return evolve_apply_path("update.pkg");
    }
    if (evolve_verify(buf, (uint32_t)n) != 0) {
        EW("evolve: TFTP payload failed CRC verify\n");
        EW("evolve: falling back to VFS update.pkg\n");
        return evolve_apply_path("update.pkg");
    }
    return evolve_stage(buf, (uint32_t)n);
}


/* ---- AIPK extract + install (0.36) ---- */
static int aipk_extract(const uint8_t *pay, uint32_t len) {
    if (len < 8) return -1;
    uint32_t magic = (uint32_t)pay[0] | ((uint32_t)pay[1] << 8) |
                     ((uint32_t)pay[2] << 16) | ((uint32_t)pay[3] << 24);
    if (magic != AIPK_MAGIC) {
        EW("evolve: payload not AIPK (opaque blob OK)\n");
        return 0; /* not an error — plain payload packages still stage */
    }
    uint32_t count = (uint32_t)pay[4] | ((uint32_t)pay[5] << 8) |
                     ((uint32_t)pay[6] << 16) | ((uint32_t)pay[7] << 24);
    uint32_t off = 8;
    EW("evolve: AIPK files=");
    ED(count);
    EW("\n");
    for (uint32_t i = 0; i < count; i++) {
        if (off + 2 > len) return -1;
        uint16_t nlen = (uint16_t)pay[off] | ((uint16_t)pay[off + 1] << 8);
        off += 2;
        if (off + nlen + 4 > len) return -1;
        char name[64];
        uint32_t cpy = nlen < 63 ? nlen : 63;
        for (uint32_t j = 0; j < cpy; j++)
            name[j] = (char)pay[off + j];
        name[cpy] = 0;
        off += nlen;
        uint32_t dlen = (uint32_t)pay[off] | ((uint32_t)pay[off + 1] << 8) |
                        ((uint32_t)pay[off + 2] << 16) | ((uint32_t)pay[off + 3] << 24);
        off += 4;
        if (off + dlen > len) return -1;
        if (vfs_write(name, (const char *)(pay + off), (int)dlen) < 0) {
            EW("evolve: write failed ");
            EW(name);
            EW("\n");
            return -1;
        }
        EW("  + ");
        EW(name);
        EW(" (");
        ED(dlen);
        EW(")\n");
        off += dlen;
    }
    return (int)count;
}

int evolve_install(const void *pkg, uint32_t len) {
    if (evolve_verify(pkg, len) < 0) {
        EW("evolve: install verify failed\n");
        return -1;
    }
    const struct aiup_header *h = (const struct aiup_header *)pkg;
    const uint8_t *pay = (const uint8_t *)pkg + sizeof(struct aiup_header);
    int n = aipk_extract(pay, h->size);
    if (n < 0) {
        EW("evolve: AIPK extract failed\n");
        return -1;
    }
    if (evolve_stage(pkg, len) < 0)
        return -1;
    EW("evolve: installed package ver=");
    EW(h->version);
    EW("\n");
    return 0;
}

int evolve_install_path(const char *path) {
    static uint8_t pkg[24576];
    int n = vfs_read_raw(path, pkg, (int)sizeof(pkg));
    if (n < 0) {
        EW("evolve: cannot read ");
        EW(path ? path : "?");
        EW("\n");
        return -1;
    }
    return evolve_install(pkg, (uint32_t)n);
}

/* ---- Kernel boot slots A/B (0.36) ---- */

static const char *boot_slot_path(char s) {
    return (s == 'A') ? BOOT_SLOT_A : BOOT_SLOT_B;
}

void evolve_boot_report(void) {
    EW("boot slots:\n");
    EW("  active=");
    char s[2] = { boot_active, 0 };
    EW(s);
    if (boot_pending) {
        EW(" pending=");
        char p[2] = { boot_pending, 0 };
        EW(p);
    }
    EW("\n");
    EW("  A=");
    EW(BOOT_SLOT_A);
    EW(" B=");
    EW(BOOT_SLOT_B);
    EW("\n");
}

int evolve_boot_stage(const void *img, uint32_t len) {
    if (!img || len < 16) return -1;
    char target = (boot_active == 'A') ? 'B' : 'A';
    const char *path = boot_slot_path(target);
    if (vfs_write(path, (const char *)img, (int)len) < 0) {
        EW("evolve: boot stage write failed\n");
        return -1;
    }
    char pbuf[4];
    pbuf[0] = target;
    pbuf[1] = '\n';
    pbuf[2] = 0;
    vfs_write(BOOT_PENDING, pbuf, 2);
    boot_pending = target;
    if (block_get())
        diskfs_sync();
    EW("evolve: boot staged → slot ");
    char s[2] = { target, 0 };
    EW(s);
    EW(" (");
    ED(len);
    EW(" bytes)\n");
    return 0;
}

int evolve_boot_commit(void) {
    if (!boot_pending) {
        EW("evolve: no pending boot slot\n");
        return -1;
    }
    char buf[4];
    buf[0] = boot_pending;
    buf[1] = '\n';
    buf[2] = 0;
    vfs_write(BOOT_ACTIVE, buf, 2);
    boot_active = boot_pending;
    boot_pending = 0;
    vfs_write(BOOT_PENDING, "", 0);
    if (block_get())
        diskfs_sync();
    EW("evolve: boot committed slot ");
    char s[2] = { boot_active, 0 };
    EW(s);
    EW("\n");
    EW("(reboot to use staged kernel image — teaching model)\n");
    return 0;
}

int evolve_boot_rollback(void) {
    char prev = (boot_active == 'A') ? 'B' : 'A';
    /* only if other slot exists */
    static uint8_t probe[16];
    int n = vfs_read_raw(boot_slot_path(prev), probe, 16);
    if (n < 16) {
        EW("evolve: no alternate boot image\n");
        return -1;
    }
    char buf[4];
    buf[0] = prev;
    buf[1] = '\n';
    buf[2] = 0;
    vfs_write(BOOT_ACTIVE, buf, 2);
    boot_active = prev;
    boot_pending = 0;
    vfs_write(BOOT_PENDING, "", 0);
    if (block_get())
        diskfs_sync();
    EW("evolve: boot rolled back to ");
    char s[2] = { boot_active, 0 };
    EW(s);
    EW("\n");
    return 0;
}

char evolve_boot_active(void) { return boot_active; }

void evolve_boot_set_active(char slot) {
    if (slot != 'A' && slot != 'B') return;
    boot_active = slot;
    char buf[4];
    buf[0] = slot;
    buf[1] = '\n';
    buf[2] = 0;
    vfs_write(BOOT_ACTIVE, buf, 2);
    EW("evolve: boot active set from bootloader → ");
    char s[2] = { slot, 0 };
    EW(s);
    EW("\n");
}
