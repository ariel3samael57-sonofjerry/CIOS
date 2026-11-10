/*
 * QEMU ramfb via fw_cfg (aarch64 virt).
 * Run with: -device ramfb
 *
 * Configures a 800x600 XRGB8888 framebuffer and registers it with fb_hal.
 */
#include "../../kernel/include/fb_hal.h"
#include "../../kernel/include/arch_hal.h"
#include <stdint.h>

#define FW_CFG_BASE   0x09020000UL
#define FW_CFG_DATA   (*(volatile uint64_t *)(FW_CFG_BASE + 0x00))
#define FW_CFG_SELECTOR (*(volatile uint16_t *)(FW_CFG_BASE + 0x08))
#define FW_CFG_DMA_ADDR (*(volatile uint64_t *)(FW_CFG_BASE + 0x10))

#define FW_CFG_FILE_DIR 0x19

#define RAMFB_WIDTH  800
#define RAMFB_HEIGHT 600
#define RAMFB_STRIDE (RAMFB_WIDTH * 4)

/* Framebuffer storage (identity-mapped BSS on QEMU virt) */
static uint8_t fb_storage[RAMFB_HEIGHT * RAMFB_STRIDE] __attribute__((aligned(4096)));
static int fb_ok;

/* big-endian helpers */
static uint32_t be32(uint32_t v) {
    return ((v & 0xff) << 24) | ((v & 0xff00) << 8) |
           ((v >> 8) & 0xff00) | ((v >> 24) & 0xff);
}
static uint64_t be64(uint64_t v) {
    return ((uint64_t)be32((uint32_t)v) << 32) | be32((uint32_t)(v >> 32));
}

struct ramfb_cfg {
    uint64_t addr;
    uint32_t fourcc;
    uint32_t flags;
    uint32_t width;
    uint32_t height;
    uint32_t stride;
} __attribute__((packed));

struct fw_cfg_file {
    uint32_t size;   /* BE */
    uint16_t select; /* BE */
    uint16_t reserved;
    char name[56];
} __attribute__((packed));

/* DMA access structure (QEMU fw_cfg DMA) */
struct fw_cfg_dma {
    uint32_t control; /* BE */
    uint32_t length;  /* BE */
    uint64_t address; /* BE */
} __attribute__((packed));

#define FW_CFG_DMA_ERROR  (1u << 0)
#define FW_CFG_DMA_READ   (1u << 1)
#define FW_CFG_DMA_SKIP   (1u << 2)
#define FW_CFG_DMA_SELECT (1u << 3)
#define FW_CFG_DMA_WRITE  (1u << 4)

static int fw_cfg_dma_op(uint16_t key, void *buf, uint32_t len, int write) {
    static struct fw_cfg_dma dma __attribute__((aligned(16)));
    uint32_t ctrl = FW_CFG_DMA_SELECT | ((uint32_t)key << 16);
    if (write)
        ctrl |= FW_CFG_DMA_WRITE;
    else
        ctrl |= FW_CFG_DMA_READ;

    dma.control = be32(ctrl);
    dma.length = be32(len);
    dma.address = be64((uint64_t)(uintptr_t)buf);

    FW_CFG_DMA_ADDR = be64((uint64_t)(uintptr_t)&dma);
    /* wait for completion: control becomes 0 or ERROR */
    for (int i = 0; i < 100000; i++) {
        uint32_t c = be32(dma.control);
        if (c == 0) return 0;
        if (c & FW_CFG_DMA_ERROR) return -1;
    }
    return -1;
}

static int find_ramfb_key(uint16_t *out_key) {
    /* Read file directory: first uint32 BE count, then entries */
    uint32_t count_be = 0;
    if (fw_cfg_dma_op(FW_CFG_FILE_DIR, &count_be, 4, 0) < 0)
        return -1;
    uint32_t count = be32(count_be);
    if (count > 64) count = 64;

    static struct fw_cfg_file files[64];
    if (fw_cfg_dma_op(FW_CFG_FILE_DIR, files,
                      4 + count * (uint32_t)sizeof(struct fw_cfg_file), 0) < 0)
        return -1;

    /* After re-read, files[0] overlays count — skip by parsing carefully */
    /* Simpler: linear scan of name strings in a second full read buffer */
    static uint8_t dir[4 + 64 * sizeof(struct fw_cfg_file)];
    if (fw_cfg_dma_op(FW_CFG_FILE_DIR, dir, (uint32_t)sizeof(dir), 0) < 0)
        return -1;
    count = be32(*(uint32_t *)dir);
    if (count > 64) count = 64;
    struct fw_cfg_file *fe = (struct fw_cfg_file *)(dir + 4);
    for (uint32_t i = 0; i < count; i++) {
        /* compare name to etc/ramfb */
        const char *want = "etc/ramfb";
        int ok = 1;
        for (int j = 0; want[j]; j++) {
            if (fe[i].name[j] != want[j]) { ok = 0; break; }
        }
        if (ok && fe[i].name[9] == 0) {
            *out_key = (uint16_t)((be32(*(uint32_t *)&fe[i].size) >> 16) & 0xffff);
            /* select is BE at offset 4 of entry: size(4) then select(2) */
            uint16_t sel = (uint16_t)(fe[i].name[0] ? 0 : 0);
            (void)sel;
            /* proper select: bytes 4-5 of entry as BE */
            uint8_t *raw = (uint8_t *)&fe[i];
            *out_key = (uint16_t)((raw[4] << 8) | raw[5]);
            return 0;
        }
    }
    return -1;
}

int arch_fb_init(void) {
    fb_ok = 0;
    uint16_t key = 0;
    if (find_ramfb_key(&key) < 0) {
        arch_write("fb: ramfb not present (use -device ramfb)\n");
        return -1;
    }

    struct ramfb_cfg cfg;
    cfg.addr = be64((uint64_t)(uintptr_t)fb_storage);
    cfg.fourcc = be32(0x34325258); /* DRM_FORMAT_XRGB8888 */
    cfg.flags = be32(0);
    cfg.width = be32(RAMFB_WIDTH);
    cfg.height = be32(RAMFB_HEIGHT);
    cfg.stride = be32(RAMFB_STRIDE);

    if (fw_cfg_dma_op(key, &cfg, (uint32_t)sizeof(cfg), 1) < 0) {
        arch_write("fb: ramfb config write failed\n");
        return -1;
    }

    extern void fb_hal_set(uint32_t *addr, uint32_t w, uint32_t h, uint32_t pitch);
    fb_hal_set((uint32_t *)fb_storage, RAMFB_WIDTH, RAMFB_HEIGHT, RAMFB_STRIDE);
    fb_hal_clear(0x1A1B26);
    fb_hal_fill_rect(0, 0, RAMFB_WIDTH, 32, 0x24283B);
    fb_hal_draw_string(12, 8, "CIOS aarch64 ramfb", 0x7AA2F7, 0x24283B);
    fb_ok = 1;
    arch_write("fb: ramfb 800x600 OK\n");
    return 0;
}

int arch_fb_active(void) { return fb_ok; }

void arch_fb_info(struct fb_info *out) {
    if (!out) return;
    out->addr = fb_ok ? (uint32_t *)fb_storage : 0;
    out->width = RAMFB_WIDTH;
    out->height = RAMFB_HEIGHT;
    out->pitch = RAMFB_STRIDE;
    out->bpp = 32;
}
