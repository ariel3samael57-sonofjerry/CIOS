static long __attribute__((naked)) cios_journal(long nr, long a0) {
    __asm__ volatile("syscall" : "+a"(nr) : "D"(a0) : "rcx","r11","memory");
    return nr;
}
