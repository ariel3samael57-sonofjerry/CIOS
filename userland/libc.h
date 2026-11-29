#pragma once
#include <stdint.h>

#define SYS_EXIT     0
#define SYS_WRITE    1
#define SYS_YIELD    2
#define SYS_GETTICKS 3
#define SYS_GETPID   4
#define SYS_OPEN     6
#define SYS_READ     7
#define SYS_CLOSE    8
#define SYS_FB_INFO  9
#define SYS_FB_FILL  10
#define SYS_FB_TEXT  11
#define SYS_POLL_IN  12
#define SYS_FORK     13
#define SYS_WAIT     14
#define SYS_GETPPID  15
#define SYS_EXEC     16
#define SYS_KILL     17
#define SYS_MOUSE    18
#define SYS_FB_FLUSH 19
#define SYS_LISTDIR  20
#define SYS_SETPGID 51
#define SYS_GETPGID 52
#define SYS_SETSID 53
#define SYS_TCSETPGRP 56
#define SYS_TCGETPGRP 57
#define SYS_SHM_CREATE 28
#define SYS_GETUID  51
#define SYS_SETUID  52
#define SYS_GETGID  53
#define SYS_SETGID  54
#define SYS_GETEUID 55
#define SYS_SETEUID 56
#define SYS_GETEGID 57
#define SYS_SETEGID 58
#define SYS_SHM_ATTACH 29
#define SYS_SHM_WRITE  30
#define SYS_SHM_BLIT   31

/* M6 #165: sys_mmap / sys_munmap (kernel #88/#89). Anonymous private
 * only: mmap(0, len, prot) returns a zero-filled mapping or MAP_FAILED;
 * munmap(addr, len) needs page-aligned args covering a live mapping. */
#define SYS_MMAP 49
#define SYS_MUNMAP 50
#define PROT_READ 1
#define PROT_WRITE 2
#define MAP_FAILED ((void *)(-1))

struct fb_user_info {
    uint32_t width;
    uint32_t height;
    uint32_t pitch;
    uint32_t bpp;
    uint32_t active;
};

struct fb_mouse {
    int x, y, buttons, present;
};

static inline long syscall3(long n, long a0, long a1, long a2) {
    long ret;
    __asm__ volatile (
        "mov %1, %%rax\n"
        "mov %2, %%rdi\n"
        "mov %3, %%rsi\n"
        "mov %4, %%rdx\n"
        "int $0x80\n"
        "mov %%rax, %0\n"
        : "=r"(ret)
        : "r"(n), "r"(a0), "r"(a1), "r"(a2)
        : "rax", "rdi", "rsi", "rdx", "memory"
    );
    return ret;
}

static inline void *mmap(void *addr, unsigned long len, int prot) {
    return (void *)syscall3(SYS_MMAP, (long)addr, (long)len, prot);
}
static inline long munmap(void *addr, unsigned long len) {
    return syscall3(SYS_MUNMAP, (long)addr, (long)len, 0);
}

static inline void exit(int code) { syscall3(SYS_EXIT, code, 0, 0); }
static inline long write(int fd, const void *buf, long len) {
    return syscall3(SYS_WRITE, fd, (long)buf, len);
}
static inline long getticks(void) { return syscall3(SYS_GETTICKS, 0, 0, 0); }
static inline long yield(void) { return syscall3(SYS_YIELD, 0, 0, 0); }

static inline long fb_info(struct fb_user_info *info) {
    return syscall3(SYS_FB_INFO, (long)info, 0, 0);
}
static inline long fb_fill(int x, int y, int w, int h, uint32_t color) {
    long a0 = ((long)(x & 0xFFFF) << 16) | (y & 0xFFFF);
    long a1 = ((long)(w & 0xFFFF) << 16) | (h & 0xFFFF);
    return syscall3(SYS_FB_FILL, a0, a1, (long)color);
}
static inline long fb_text(int x, int y, const char *s, uint32_t fg) {
    long a0 = ((long)(x & 0xFFFF) << 16) | (y & 0xFFFF);
    return syscall3(SYS_FB_TEXT, a0, (long)s, (long)fg);
}
static inline long fb_flush(void) { return syscall3(SYS_FB_FLUSH, 0, 0, 0); }
static inline long poll_input(void) { return syscall3(SYS_POLL_IN, 0, 0, 0); }
static inline long mouse(struct fb_mouse *m) {
    return syscall3(SYS_MOUSE, (long)m, 0, 0);
}

static inline long open(const char *path) {
    return syscall3(SYS_OPEN, (long)path, 0, 0);
}
static inline long read(int fd, void *buf, long n) {
    return syscall3(SYS_READ, fd, (long)buf, n);
}
static inline long close(int fd) {
    return syscall3(SYS_CLOSE, fd, 0, 0);
}
static inline long setpgid(int pid, int pgid) {
    return syscall3(SYS_SETPGID, pid, pgid, 0);
}
static inline long getpgid(int pid) {
    return syscall3(SYS_GETPGID, pid, 0, 0);
}
static inline long setsid(void) {
    return syscall3(SYS_SETSID, 0, 0, 0);
}
static inline long tcsetpgrp(int pgid) {
    return syscall3(SYS_TCSETPGRP, pgid, 0, 0);
}
static inline long tcgetpgrp(void) {
    return syscall3(SYS_TCGETPGRP, 0, 0, 0);
}

static inline long listdir(char *buf, long max) {
    return syscall3(SYS_LISTDIR, (long)buf, max, 0);
}

static inline long getuid(void) { return syscall3(SYS_GETUID, 0, 0, 0); }
static inline long setuid(int uid) { return syscall3(SYS_SETUID, uid, 0, 0); }
static inline long getgid(void) { return syscall3(SYS_GETGID, 0, 0, 0); }
static inline long setgid(int gid) { return syscall3(SYS_SETGID, gid, 0, 0); }
static inline long geteuid(void) { return syscall3(SYS_GETEUID, 0, 0, 0); }
static inline long seteuid(int euid) { return syscall3(SYS_SETEUID, euid, 0, 0); }
static inline long getegid(void) { return syscall3(SYS_GETEGID, 0, 0, 0); }
static inline long setegid(int egid) { return syscall3(SYS_SETEGID, egid, 0, 0); }

#define SYS_DAMAGE_POST 22
#define SYS_DAMAGE_POLL 23
static inline long damage_post(int x, int y, int w, int h) {
    long a0 = ((long)(x & 0xFFFF) << 16) | (y & 0xFFFF);
    long a1 = ((long)(w & 0xFFFF) << 16) | (h & 0xFFFF);
    return syscall3(SYS_DAMAGE_POST, a0, a1, 0);
}
static inline long damage_poll(void) {
    return syscall3(SYS_DAMAGE_POLL, 0, 0, 0);
}


static inline long shm_create(const char *name, int w, int h) {
    return syscall3(SYS_SHM_CREATE, (long)name, w, h);
}
static inline long shm_attach(const char *name) {
    return syscall3(SYS_SHM_ATTACH, (long)name, 0, 0);
}
static inline long shm_write(int id, unsigned off, const void *buf, long len) {
    long a0 = ((long)(off & 0xFFFF) << 16) | (id & 0xFFFF);
    return syscall3(SYS_SHM_WRITE, a0, (long)buf, len);
}
static inline long shm_blit(int id, int x, int y) {
    long a1 = ((long)(x & 0xFFFF) << 16) | (y & 0xFFFF);
    return syscall3(SYS_SHM_BLIT, id, a1, 0);
}

/* Implemented in userland/libc.c. */
long getpid(void);
void _exit(int code);
unsigned long strlen(const char *s);
void print(const char *s);
void print_dec(long v);
void print_hex(unsigned long v);

/* M6 #165: implemented in userland/malloc.c over sys_mmap. */
void *malloc(unsigned long n);
void free(void *p);
void *calloc(unsigned long n, unsigned long sz);
void *realloc(void *p, unsigned long n);
