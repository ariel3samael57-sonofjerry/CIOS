/* CIOS 0.60 — userspace init (Phase Q4)
 * Boot policy: announce → exec compositor → exit if exec fails
 */
typedef long int64_t;

#define SYS_EXIT  0
#define SYS_WRITE 1
#define SYS_EXEC  16

static long sc3(long n, long a0, long a1, long a2) {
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
        : "rax", "rdi", "rsi", "rdx", "memory");
    return ret;
}

static void w(const char *s) {
    long n = 0;
    while (s[n]) n++;
    sc3(SYS_WRITE, 1, (long)s, n);
}

void _start(void) {
    w("init: CIOS userspace init 0.60 (Q4)\n");
    w("init: launching bin/compositor\n");
    long r = sc3(SYS_EXEC, (long)"bin/compositor", 0, 0);
    /* exec only returns on failure */
    w("init: compositor exec failed, code=");
    /* tiny itoa */
    char b[16];
    long v = r < 0 ? -r : r;
    int i = 0;
    if (v == 0) b[i++] = '0';
    while (v && i < 15) { b[i++] = '0' + (v % 10); v /= 10; }
    if (r < 0) w("-");
    while (i--) {
        char c[2] = { b[i], 0 };
        sc3(SYS_WRITE, 1, (long)c, 1);
    }
    w("\ninit: falling through to exit\n");
    sc3(SYS_EXIT, 1, 0, 0);
    for (;;) {}
}
