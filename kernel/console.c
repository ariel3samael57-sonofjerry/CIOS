#include "include/kernel.h"
#include "include/proc.h"

static volatile uint16_t *const VGA = (uint16_t *)0xB8000;
static size_t row = 0, col = 0;
static uint8_t attr = 0x07;
static int serial_ready;

static inline void outb(uint16_t port, uint8_t value) {
    __asm__ volatile ("outb %0,%1" : : "a"(value), "Nd"(port));
}
static inline uint8_t inb(uint16_t port) {
    uint8_t v;
    __asm__ volatile ("inb %1,%0" : "=a"(v) : "Nd"(port));
    return v;
}

static void serial_init(void) {
    outb(0x3F8 + 1, 0x00);
    outb(0x3F8 + 3, 0x80);
    outb(0x3F8 + 0, 0x03);
    outb(0x3F8 + 1, 0x00);
    outb(0x3F8 + 3, 0x03);
    outb(0x3F8 + 2, 0xC7);
    outb(0x3F8 + 4, 0x0B);
    serial_ready = 1;
}

static void serial_putc(char c) {
    if (!serial_ready) return;
    for (int i = 0; i < 10000; i++)
        if (inb(0x3FD) & 0x20) break;
    outb(0x3F8, (uint8_t)c);
}

static void putc(char c) {
    serial_putc(c);
    if (c == '\n') { serial_putc('\r'); row++; col = 0; return; }
    VGA[row * 80 + col] = ((uint16_t)attr << 8) | (uint8_t)c;
    if (++col >= 80) { col = 0; row++; }
    if (row >= 25) row = 0;
}

void console_clear(void) {
    serial_init();
    for (size_t i = 0; i < 80 * 25; ++i)
        VGA[i] = ((uint16_t)attr << 8) | ' ';
    row = col = 0;
}

void console_write(const char *s) {
    while (*s) putc(*s++);
}

void console_write_hex(uint64_t v) {
    const char *hex = "0123456789abcdef";
    console_write("0x");
    for (int i = 15; i >= 0; --i) putc(hex[(v >> (i * 4)) & 0xf]);
}

void console_write_dec(uint64_t v) {
    char buf[21];
    int i = 20;
    buf[i] = 0;
    if (!v) { putc('0'); return; }
    while (v && i) { buf[--i] = '0' + (v % 10); v /= 10; }
    console_write(&buf[i]);
}

/* M5 #158: foreground process group of the console tty (job control).
 * The tty remembers which process group is in the foreground; Ctrl-C
 * (console_sigint_foreground) signals that group only, and only the
 * foreground group may read from the tty. Group membership itself lives
 * in struct proc (proc_setpgid, #157); the console just tracks which
 * group is foreground here. */
static int console_fg_pgid = 1;

int console_tcsetpgrp(int pgid) {
    if (pgid <= 0) return -1;
    if (!proc_pgrp_exists(pgid)) return -1;
    console_fg_pgid = pgid;
    /* Keep the pid-based foreground marker (proc_report [fg]) in sync
     * when the group leader exists as a pid (leader pid == pgid). */
    if (proc_find(pgid)) proc_set_fg(pgid);
    return 0;
}

int console_tcgetpgrp(void) { return console_fg_pgid; }

int console_is_foreground(int pid) {
    return proc_getpgid(pid) == console_fg_pgid;
}

void console_sigint_foreground(void) {
    proc_signal_pgrp(console_fg_pgid, SIGINT);
}

/* Ctrl-C entry point for the input layer. */
void console_ctrl_c(void) { console_sigint_foreground(); }
