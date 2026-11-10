/*
 * PS/2 keyboard + mouse (x86 / QEMU).
 */
#include "include/ps2.h"
#include <stdint.h>

#if defined(__x86_64__) || defined(__amd64__)

static inline uint8_t inb(uint16_t p) {
    uint8_t v; __asm__ volatile ("inb %1,%0" : "=a"(v) : "Nd"(p)); return v;
}
static inline void outb(uint16_t p, uint8_t v) {
    __asm__ volatile ("outb %0,%1" :: "a"(v), "Nd"(p));
}

#define PS2_DATA 0x60
#define PS2_STAT 0x64

static int mouse_on;
static int mx, my, mbuttons;
static int pack_idx;
static uint8_t pack[3];
static int screen_w = 800, screen_h = 600;

static void wait_write(void) {
    for (int i = 0; i < 100000; i++)
        if (!(inb(PS2_STAT) & 2)) return;
}
static void wait_read(void) {
    for (int i = 0; i < 100000; i++)
        if (inb(PS2_STAT) & 1) return;
}
static void write_cmd(uint8_t c) { wait_write(); outb(PS2_STAT, c); }
static void write_data(uint8_t d) { wait_write(); outb(PS2_DATA, d); }
static uint8_t read_data(void) { wait_read(); return inb(PS2_DATA); }
static void write_mouse(uint8_t d) {
    write_cmd(0xD4);
    write_data(d);
    (void)read_data();
}

static void handle_mouse_byte(uint8_t d) {
    if (pack_idx == 0 && !(d & 0x08))
        return;
    pack[pack_idx++] = d;
    if (pack_idx < 3)
        return;
    pack_idx = 0;
    int dx = (int8_t)pack[1];
    int dy = (int8_t)pack[2];
    mbuttons = pack[0] & 0x07;
    mx += dx;
    my -= dy;
    if (mx < 0) mx = 0;
    if (my < 0) my = 0;
    if (mx >= screen_w) mx = screen_w - 1;
    if (my >= screen_h) my = screen_h - 1;
}

void ps2_init(void) {
    mouse_on = 0;
    mx = 100;
    my = 100;
    mbuttons = 0;
    pack_idx = 0;

    /* Drain with hard iteration limit */
    for (int i = 0; i < 256; i++) {
        if (!(inb(PS2_STAT) & 1)) break;
        (void)inb(PS2_DATA);
    }

    /* Enable aux device; ignore failures on broken controllers */
    write_cmd(0xA8);
    write_cmd(0x20);
    wait_read();
    uint8_t cb = 0;
    if (inb(PS2_STAT) & 1)
        cb = inb(PS2_DATA);
    cb |= 0x02;
    cb &= (uint8_t)~0x20;
    write_cmd(0x60);
    write_data(cb);

    write_mouse(0xFF);
    for (volatile int i = 0; i < 20000; i++) ;
    for (int i = 0; i < 64; i++) {
        if (!(inb(PS2_STAT) & 1)) break;
        (void)inb(PS2_DATA);
    }

    write_mouse(0xF6);
    write_mouse(0xF4);
    mouse_on = 1;
}

int ps2_poll_key(void) {
    if (!(inb(PS2_STAT) & 1))
        return -1;
    uint8_t st = inb(PS2_STAT);
    uint8_t d = inb(PS2_DATA);
    if (st & 0x20) {
        if (mouse_on)
            handle_mouse_byte(d);
        return -1;
    }
    return (int)d;
}

void ps2_mouse_poll(struct ps2_mouse *out) {
    while (inb(PS2_STAT) & 1) {
        uint8_t st = inb(PS2_STAT);
        uint8_t d = inb(PS2_DATA);
        if (st & 0x20) {
            if (mouse_on)
                handle_mouse_byte(d);
        } else {
            /* leave keyboard byte — caller uses ps2_poll_key */
            break;
        }
    }
    if (out) {
        out->x = mx;
        out->y = my;
        out->buttons = mbuttons;
        out->present = mouse_on;
    }
}

int ps2_mouse_present(void) { return mouse_on; }

void ps2_set_screen(int w, int h) {
    if (w > 0) screen_w = w;
    if (h > 0) screen_h = h;
}

#else
void ps2_init(void) {}
int ps2_poll_key(void) { return -1; }
void ps2_mouse_poll(struct ps2_mouse *out) {
    if (out) { out->x = out->y = out->buttons = 0; out->present = 0; }
}
int ps2_mouse_present(void) { return 0; }
void ps2_set_screen(int w, int h) { (void)w; (void)h; }
#endif
