/* CIOS aarch64 userspace hello — position-independent strings (arena load) */
typedef unsigned long ulong;

static inline long svc3(long n, long a0, long a1, long a2) {
    register long x0 __asm__("x0") = n;
    register long x1 __asm__("x1") = a0;
    register long x2 __asm__("x2") = a1;
    register long x3 __asm__("x3") = a2;
    __asm__ volatile("svc #0" : "+r"(x0) : "r"(x1), "r"(x2), "r"(x3) : "memory");
    return x0;
}

void _start(void) {
    /* Build message on stack so we don't depend on linked VA */
    char msg[32];
    const char *s = "Hello from aarch64 ELF!\n";
    int i = 0;
    while (s[i] && i < 31) { msg[i] = s[i]; i++; }
    msg[i] = 0;
    /* s is still absolute — copy via byte literals instead */
    char m2[28];
    m2[0]='H'; m2[1]='e'; m2[2]='l'; m2[3]='l'; m2[4]='o';
    m2[5]=' '; m2[6]='f'; m2[7]='r'; m2[8]='o'; m2[9]='m';
    m2[10]=' '; m2[11]='a'; m2[12]='a'; m2[13]='r'; m2[14]='c';
    m2[15]='h'; m2[16]='6'; m2[17]='4'; m2[18]=' '; m2[19]='E';
    m2[20]='L'; m2[21]='F'; m2[22]='!'; m2[23]='\n'; m2[24]=0;
    svc3(1, 1, (long)m2, 24);
    svc3(4, 0, 0, 0); /* getpid */
    char m3[28];
    m3[0]='u'; m3[1]='s'; m3[2]='e'; m3[3]='r'; m3[4]='l';
    m3[5]='a'; m3[6]='n'; m3[7]='d'; m3[8]=' '; m3[9]='E';
    m3[10]='L'; m3[11]='F'; m3[12]=' '; m3[13]='o'; m3[14]='k';
    m3[15]='\n'; m3[16]=0;
    svc3(1, 1, (long)m3, 16);
    svc3(0, 0, 0, 0);
    for (;;) __asm__ volatile("wfe");
}
