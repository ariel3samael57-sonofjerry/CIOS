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

static void serial_write_str(const char *s, int64_t len) {
    for (int64_t i = 0; i < len; i++) { rept_serial_putc(s[i]); }
}

/* Format an i64 into buf (at least 32 bytes); returns the length. */
static int format_i64(int64_t v, char *buf) {
    int n = 0;
    if (v == 0) { buf[n++] = '0'; return n; }
    int neg = 0;
    uint64_t u;
    if (v < 0) { neg = 1; u = (uint64_t)(-(v + 1)) + 1; }
    else       { u = (uint64_t)v; }
    char tmp[32];
    int m = 0;
    while (u > 0) { tmp[m++] = '0' + (u % 10); u /= 10; }
    if (neg) { buf[n++] = '-'; }
    for (int i = m - 1; i >= 0; i--) { buf[n++] = tmp[i]; }
    return n;
}

/* Format an f64 like "%f" (6 fractional digits) into buf (at least 64
 * bytes); returns the length. No trailing newline. */
static int format_f64(double v, char *buf) {
    int n = 0;
    if (v != v) { buf[n++] = 'n'; buf[n++] = 'a'; buf[n++] = 'n'; return n; }
    if (v < 0) { buf[n++] = '-'; v = -v; }
    if (v > 9.0e18) { buf[n++] = 'i'; buf[n++] = 'n'; buf[n++] = 'f'; return n; }
    int64_t ip = (int64_t)v;
    n += format_i64(ip, buf + n);
    buf[n++] = '.';
    double frac = v - (double)ip;
    for (int i = 0; i < 6; i++) {
        frac *= 10.0;
        int digit = (int)frac;
        buf[n++] = '0' + digit;
        frac -= digit;
    }
    return n;
}

static void serial_write_i64(int64_t v) {
    char buf[32];
    serial_write_str(buf, format_i64(v, buf));
}

void rept_serial_print_str(const char *s, int64_t len) {
    serial_write_str(s, len);
    rept_serial_putc('\n');
}

void rept_serial_print_i64(int64_t v) {
    serial_write_i64(v);
    rept_serial_putc('\n');
}

void rept_serial_print_f64(double v) {
    char buf[64];
    serial_write_str(buf, format_f64(v, buf));
    rept_serial_putc('\n');
}

void rept_serial_print_bool(int8_t v) {
    if (v) { rept_serial_print_str("true", 4); }
    else   { rept_serial_print_str("false", 5); }
}

// ---------- MemoryMap fields ----------
// Same semantics as the interpreter (eval.rs read_field): usable_bytes
// sums lengths of kind==1 (usable) regions; total_bytes sums all lengths.
// Layout mirrors rept-elf MemoryMap/MemoryRegion (repr(C)): MemoryMap
// { entries: *mut MemoryRegion, count: u64 }, MemoryRegion
// { base: u64, length: u64, kind: u32 } (stride 24).
typedef struct { uint64_t base; uint64_t length; uint32_t kind; uint32_t _pad; } ReptMemoryRegion;
typedef struct { ReptMemoryRegion *entries; uint64_t count; } ReptMemoryMap;

int64_t rept_mmap_usable_bytes(ReptMemoryMap *m) {
    int64_t total = 0;
    if (!m) return 0;
    for (uint64_t i = 0; i < m->count; i++) {
        if (m->entries[i].kind == 1) total += (int64_t)m->entries[i].length;
    }
    return total;
}

int64_t rept_mmap_total_bytes(ReptMemoryMap *m) {
    int64_t total = 0;
    if (!m) return 0;
    for (uint64_t i = 0; i < m->count; i++) {
        total += (int64_t)m->entries[i].length;
    }
    return total;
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

// ---------- String helpers ----------
// Same ReptStr ABI as the host runtime (runtime.c): {ptr, len}.
// Allocations use the bump heap (rept_alloc); there is no libc here.

typedef struct {
    const char *ptr;
    int64_t     len;
} ReptStr;

int64_t rept_str_len(ReptStr s) {
    int64_t n = 0;
    for (int64_t i = 0; i < s.len; i++) {
        if (((unsigned char)s.ptr[i] & 0xC0) != 0x80) n++;
    }
    return n;
}

int8_t rept_str_eq(ReptStr a, ReptStr b) {
    if (a.len != b.len) return 0;
    for (int64_t i = 0; i < a.len; i++) {
        if (a.ptr[i] != b.ptr[i]) return 0;
    }
    return 1;
}

ReptStr rept_str_concat(ReptStr a, ReptStr b) {
    int64_t total = a.len + b.len;
    char *buf = (char *)rept_alloc(total);
    for (int64_t i = 0; i < a.len; i++) buf[i] = a.ptr[i];
    for (int64_t i = 0; i < b.len; i++) buf[a.len + i] = b.ptr[i];
    ReptStr r = { buf, total };
    return r;
}

ReptStr rept_int_to_str(int64_t v) {
    char tmp[32];
    int n = format_i64(v, tmp);
    char *buf = (char *)rept_alloc(n);
    for (int i = 0; i < n; i++) buf[i] = tmp[i];
    ReptStr r = { buf, n };
    return r;
}

ReptStr rept_float_to_str(double v) {
    char tmp[64];
    int n = format_f64(v, tmp);
    char *buf = (char *)rept_alloc(n);
    for (int i = 0; i < n; i++) buf[i] = tmp[i];
    ReptStr r = { buf, n };
    return r;
}

ReptStr rept_bool_to_str(int8_t v) {
    if (v) { ReptStr r = { "true", 4 }; return r; }
    ReptStr r = { "false", 5 };
    return r;
}
