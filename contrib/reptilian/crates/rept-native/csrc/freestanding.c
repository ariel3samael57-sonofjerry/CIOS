// Freestanding runtime for `rept build --os` / `rept kernel`.

#include <stdint.h>
#include <stddef.h>

// ---------- Port I/O ----------

static inline void outb(uint16_t port, uint8_t val) {
    __asm__ volatile ("outb %0, %1" : : "a"(val), "Nd"(port));
}
static inline uint8_t inb(uint16_t port) {
    uint8_t r;
    __asm__ volatile ("inb %1, %0" : "=a"(r) : "Nd"(port));
    return r;
}
void rept_port_out(uint16_t port, uint8_t val) { outb(port, val); }
uint8_t rept_port_in(uint16_t port)            { return inb(port); }

// ---------- Volatile memory ----------

uint64_t rept_volatile_read(uint64_t *addr) { return *addr; }
void rept_volatile_write(uint64_t *addr, uint64_t val) { *addr = val; }

// ---------- CPU control ----------

void rept_hlt(void) { __asm__ volatile ("hlt"); }
void rept_cli(void) { __asm__ volatile ("cli"); }
void rept_sti(void) { __asm__ volatile ("sti"); }

uint64_t rept_rdmsr(uint32_t msr) {
    uint32_t lo, hi;
    __asm__ volatile ("rdmsr" : "=a"(lo), "=d"(hi) : "c"(msr));
    return ((uint64_t)hi << 32) | lo;
}
void rept_wrmsr(uint32_t msr, uint64_t value) {
    uint32_t lo = (uint32_t)value;
    uint32_t hi = (uint32_t)(value >> 32);
    __asm__ volatile ("wrmsr" : : "a"(lo), "d"(hi), "c"(msr));
}

typedef struct { uint32_t eax, ebx, ecx, edx; } CpuidResult;
void rept_cpuid(uint32_t leaf, CpuidResult *out) {
    uint32_t a, b, c, d;
    __asm__ volatile ("cpuid" : "=a"(a), "=b"(b), "=c"(c), "=d"(d) : "a"(leaf));
    out->eax = a; out->ebx = b; out->ecx = c; out->edx = d;
}

// ---------- Serial console ----------

#define COM1 0x3F8

void rept_serial_init(void) {
    outb(COM1 + 1, 0x00);
    outb(COM1 + 3, 0x80);
    outb(COM1 + 0, 0x03);
    outb(COM1 + 1, 0x00);
    outb(COM1 + 3, 0x03);
    outb(COM1 + 2, 0xC7);
    outb(COM1 + 4, 0x0B);
}

void rept_serial_putc(char c) {
    while ((inb(COM1 + 5) & 0x20) == 0) {}
    outb(COM1, (uint8_t)c);
}

void rept_serial_print_str(const char *s, int64_t len) {
    for (int64_t i = 0; i < len; i++) { rept_serial_putc(s[i]); }
    rept_serial_putc('\n');
}

void rept_serial_print_i64(int64_t v) {
    char buf[32];
    int n = 0;
    if (v == 0) { buf[n++] = '0'; }
    else {
        int neg = 0;
        uint64_t u;
        if (v < 0) { neg = 1; u = (uint64_t)(-v); }
        else       { u = (uint64_t)v; }
        char tmp[32];
        int m = 0;
        while (u > 0) { tmp[m++] = '0' + (u % 10); u /= 10; }
        if (neg) { buf[n++] = '-'; }
        for (int i = m - 1; i >= 0; i--) { buf[n++] = tmp[i]; }
    }
    rept_serial_print_str(buf, n);
}

void rept_serial_print_bool(int8_t v) {
    if (v) { rept_serial_print_str("true", 4); }
    else   { rept_serial_print_str("false", 5); }
}

// ---------- Bump allocator ----------

static uint8_t *heap_base = 0;
static uint8_t *heap_end  = 0;
static uint8_t *heap_cur  = 0;

void rept_heap_init(uint8_t *base, uint64_t size) {
    heap_base = base;
    heap_end  = base + size;
    heap_cur  = base;
}
void *rept_alloc(int64_t n) {
    if (n < 0) { return 0; }
    uint64_t need = (uint64_t)n;
    need = (need + 15) & ~15ull;
    if (heap_cur + need > heap_end) { return 0; }
    void *p = heap_cur;
    heap_cur += need;
    return p;
}
void rept_free(void *p) { (void)p; }
uint64_t rept_heap_used(void) { return (uint64_t)(heap_cur - heap_base); }

// ---------- Panic ----------

__attribute__((noreturn))
void rept_panic(const char *msg, int64_t len) {
    rept_serial_print_str(msg, len);
    rept_hlt();
    __builtin_unreachable();
}