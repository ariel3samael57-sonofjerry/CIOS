/*
 * CPU identification (CPUID) for x86-64 / amd64.
 * Works on Intel, AMD, and other long-mode capable vendors.
 */
#include "include/kernel.h"

struct cpu_info {
    char vendor[13];
    char brand[49];
    uint32_t max_leaf;
    uint32_t max_ext;
    uint32_t family;
    uint32_t model;
    uint32_t stepping;
    /* features */
    int long_mode;   /* always 1 if we booted */
    int nx;
    int pse;
    int pae;
    int apic;
    int x2apic;
    int tsc;
    int sse;
    int sse2;
    int avx;
    int fsgsbase;
    int invariant_tsc;
    int hypervisor;
};

static struct cpu_info cpu;

static void cpuid(uint32_t leaf, uint32_t *a, uint32_t *b, uint32_t *c, uint32_t *d) {
    __asm__ volatile ("cpuid"
                      : "=a"(*a), "=b"(*b), "=c"(*c), "=d"(*d)
                      : "a"(leaf), "c"(0));
}

static void cpuid_c(uint32_t leaf, uint32_t sub, uint32_t *a, uint32_t *b, uint32_t *c, uint32_t *d) {
    __asm__ volatile ("cpuid"
                      : "=a"(*a), "=b"(*b), "=c"(*c), "=d"(*d)
                      : "a"(leaf), "c"(sub));
}

void cpu_init(void) {
    uint32_t a, b, c, d;
    int i;

    for (i = 0; i < 13; i++) cpu.vendor[i] = 0;
    for (i = 0; i < 49; i++) cpu.brand[i] = 0;

    cpuid(0, &a, &b, &c, &d);
    cpu.max_leaf = a;
    /* vendor string is EBX+EDX+ECX */
    *(uint32_t *)&cpu.vendor[0] = b;
    *(uint32_t *)&cpu.vendor[4] = d;
    *(uint32_t *)&cpu.vendor[8] = c;
    cpu.vendor[12] = 0;

    cpuid(1, &a, &b, &c, &d);
    cpu.stepping = a & 0xF;
    cpu.model = (a >> 4) & 0xF;
    cpu.family = (a >> 8) & 0xF;
    {
        uint32_t ef = (a >> 20) & 0xFF;
        uint32_t em = (a >> 16) & 0xF;
        if (cpu.family == 0xF)
            cpu.family += ef;
        if (cpu.family == 0x6 || cpu.family == 0xF)
            cpu.model += (em << 4);
    }
    cpu.pae  = (d >> 6) & 1;
    cpu.apic = (d >> 9) & 1;
    cpu.tsc  = (d >> 4) & 1;
    cpu.sse  = (d >> 25) & 1;
    cpu.sse2 = (d >> 26) & 1;
    cpu.nx   = 0; /* from extended */
    cpu.x2apic = (c >> 21) & 1;
    cpu.avx  = (c >> 28) & 1;
    cpu.hypervisor = (c >> 31) & 1;

    cpuid(0x80000000u, &a, &b, &c, &d);
    cpu.max_ext = a;
    if (cpu.max_ext >= 0x80000001u) {
        cpuid(0x80000001u, &a, &b, &c, &d);
        cpu.long_mode = (d >> 29) & 1;
        cpu.nx = (d >> 20) & 1;
        cpu.pse = (d >> 3) & 1;
    } else {
        cpu.long_mode = 1; /* we are running in long mode */
    }

    if (cpu.max_ext >= 0x80000004u) {
        uint32_t *br = (uint32_t *)cpu.brand;
        cpuid(0x80000002u, &br[0], &br[1], &br[2], &br[3]);
        cpuid(0x80000003u, &br[4], &br[5], &br[6], &br[7]);
        cpuid(0x80000004u, &br[8], &br[9], &br[10], &br[11]);
        cpu.brand[48] = 0;
        /* trim leading spaces */
        i = 0;
        while (cpu.brand[i] == ' ') i++;
        if (i) {
            int j = 0;
            while (cpu.brand[i]) cpu.brand[j++] = cpu.brand[i++];
            cpu.brand[j] = 0;
        }
    }

    if (cpu.max_leaf >= 7) {
        cpuid_c(7, 0, &a, &b, &c, &d);
        cpu.fsgsbase = b & 1;
    }

    if (cpu.max_ext >= 0x80000007u) {
        cpuid(0x80000007u, &a, &b, &c, &d);
        cpu.invariant_tsc = (d >> 8) & 1;
    }
}

const char *cpu_vendor(void) { return cpu.vendor; }
const char *cpu_brand(void) { return cpu.brand[0] ? cpu.brand : "unknown"; }
int cpu_has_nx(void) { return cpu.nx; }
int cpu_has_apic(void) { return cpu.apic; }
int cpu_has_sse2(void) { return cpu.sse2; }

void cpu_report(void) {
    console_write("CPU: ");
    console_write(cpu.vendor);
    console_write(" | ");
    console_write(cpu_brand());
    console_write("\n");
    console_write("     family=");
    console_write_dec(cpu.family);
    console_write(" model=");
    console_write_dec(cpu.model);
    console_write(" stepping=");
    console_write_dec(cpu.stepping);
    console_write("\n     features:");
    if (cpu.long_mode) console_write(" lm");
    if (cpu.nx) console_write(" nx");
    if (cpu.pae) console_write(" pae");
    if (cpu.apic) console_write(" apic");
    if (cpu.x2apic) console_write(" x2apic");
    if (cpu.tsc) console_write(" tsc");
    if (cpu.invariant_tsc) console_write(" invtsc");
    if (cpu.sse) console_write(" sse");
    if (cpu.sse2) console_write(" sse2");
    if (cpu.avx) console_write(" avx");
    if (cpu.fsgsbase) console_write(" fsgsbase");
    if (cpu.hypervisor) console_write(" hypervisor");
    console_write("\n");
}
