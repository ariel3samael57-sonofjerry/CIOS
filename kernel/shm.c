#include "include/shm.h"
#include "include/kernel.h"
#include "include/proc.h"
#include "include/journal.h"
#include "include/damage.h"

static struct shm_region regs[SHM_MAX];

void shm_init(void) {
    for (int i = 0; i < SHM_MAX; i++) {
        regs[i].used = 0;
        regs[i].name[0] = 0;
        regs[i].owner_pid = 0;
        regs[i].client_id = i + 1;
        regs[i].w = regs[i].h = 0;
    }
}

static int streq(const char *a, const char *b) {
    while (*a && *b && *a == *b) { a++; b++; }
    return *a == 0 && *b == 0;
}

int shm_create(const char *name, uint32_t w, uint32_t h) {
    if (!name || !name[0]) return -1;
    if (w == 0) w = 64;
    if (h == 0) h = 64;
    if (w * h * 4 > SHM_BYTES) {
        /* clamp */
        h = SHM_BYTES / (w * 4);
        if (h == 0) return -1;
    }
    for (int i = 0; i < SHM_MAX; i++) {
        if (regs[i].used && streq(regs[i].name, name))
            return -1; /* exists */
    }
    for (int i = 0; i < SHM_MAX; i++) {
        if (regs[i].used) continue;
        int n = 0;
        while (name[n] && n < SHM_NAME - 1) {
            regs[i].name[n] = name[n];
            n++;
        }
        regs[i].name[n] = 0;
        regs[i].used = 1;
        regs[i].owner_pid = proc_getpid();
        regs[i].w = w;
        regs[i].h = h;
        for (uint32_t j = 0; j < SHM_BYTES; j++) regs[i].data[j] = 0;
        journal_log(0, "shm create");
        return i;
    }
    return -1;
}

int shm_attach(const char *name) {
    if (!name) return -1;
    for (int i = 0; i < SHM_MAX; i++)
        if (regs[i].used && streq(regs[i].name, name))
            return i;
    return -1;
}

int shm_write(int id, uint32_t off, const void *buf, uint32_t len) {
    if (id < 0 || id >= SHM_MAX || !regs[id].used || !buf) return -1;
    if (off >= SHM_BYTES) return -1;
    if (off + len > SHM_BYTES) len = SHM_BYTES - off;
    const uint8_t *s = (const uint8_t *)buf;
    for (uint32_t i = 0; i < len; i++)
        regs[id].data[off + i] = s[i];
    damage_post_client(regs[id].client_id, 0, 0, (int)regs[id].w, (int)regs[id].h);
    return (int)len;
}

int shm_read(int id, uint32_t off, void *buf, uint32_t len) {
    if (id < 0 || id >= SHM_MAX || !regs[id].used || !buf) return -1;
    if (off >= SHM_BYTES) return 0;
    if (off + len > SHM_BYTES) len = SHM_BYTES - off;
    uint8_t *d = (uint8_t *)buf;
    for (uint32_t i = 0; i < len; i++)
        d[i] = regs[id].data[off + i];
    return (int)len;
}

uint8_t *shm_ptr(int id) {
    if (id < 0 || id >= SHM_MAX || !regs[id].used) return 0;
    return regs[id].data;
}

int shm_destroy(int id) {
    if (id < 0 || id >= SHM_MAX || !regs[id].used) return -1;
    regs[id].used = 0;
    regs[id].name[0] = 0;
    return 0;
}

int shm_blit(int id, int x, int y) {
    if (id < 0 || id >= SHM_MAX || !regs[id].used) return -1;
    if (!fb_active()) return -1;
    uint32_t w = regs[id].w;
    uint32_t h = regs[id].h;
    const uint32_t *px = (const uint32_t *)(void *)regs[id].data;
    for (uint32_t row = 0; row < h; row++) {
        for (uint32_t col = 0; col < w; col++) {
            uint32_t c = px[row * w + col];
            fb_put_pixel(x + (int)col, y + (int)row, c);
        }
    }
    return 0;
}

void shm_report(void) {
    console_write("shm regions:\n");
    for (int i = 0; i < SHM_MAX; i++) {
        if (!regs[i].used) continue;
        console_write("  #");
        console_write_dec((uint64_t)i);
        console_write(" ");
        console_write(regs[i].name);
        console_write(" ");
        console_write_dec(regs[i].w);
        console_write("x");
        console_write_dec(regs[i].h);
        console_write(" pid=");
        console_write_dec((uint64_t)(uint32_t)regs[i].owner_pid);
        console_write("\n");
    }
}
