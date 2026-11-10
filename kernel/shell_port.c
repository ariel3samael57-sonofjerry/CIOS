#include <stdint.h>
/*
 * Portable CIOS shell (M4) — works on all arches via arch_hal + vfs + proc.
 * On x86_64 the rich shell.c remains available; this is the shared CLI.
 */
#include "include/arch_hal.h"
#include "include/vfs.h"
#include "include/proc.h"
#include "include/syscall.h"
#include "include/diskfs.h"
#include "include/block.h"
#include "include/net.h"
#include "include/arp.h"
#include "include/ipv4.h"
#include "include/udp.h"
#include "include/dhcp.h"
#include "include/netcfg.h"

#define LINE_MAX 128

static int streq(const char *a, const char *b) {
    while (*a && *b && *a == *b) { a++; b++; }
    return *a == *b;
}
static int starts(const char *s, const char *p) {
    while (*p) { if (*s++ != *p++) return 0; }
    return 1;
}
static void skip_ws(const char **s) {
    while (**s == ' ' || **s == '\t') (*s)++;
}

static void write_dec(uint64_t v) {
    char buf[24];
    int i = 0;
    if (!v) { arch_write("0"); return; }
    while (v) { buf[i++] = '0' + (v % 10); v /= 10; }
    while (i--) {
        char c[2] = { buf[i], 0 };
        arch_write(c);
    }
}

static void cmd_help(void) {
    arch_write("CIOS portable shell (M4)\n");
    arch_write("  help / version / uname\n");
    arch_write("  ls / cat <file>\n");
    arch_write("  ps / ticks / pid / uptime / sleep N\n");
    arch_write("  echo <text>\n");
    arch_write("  exit\n");
    arch_write("  disk / mount / sync / format\n");
    arch_write("  net / netsend / netrecv / netrx\n");
    arch_write("  arp / arping [gw]\n");
    arch_write("  ping [gw]\n");
    arch_write("  dns [name]   (UDP A query)\n");
    arch_write("  udp          (alias for dns example.com)\n");
    arch_write("  dhcp         (DHCP discover/request)\n");
    arch_write("  netcfg       (show IP config)\n");
}

static void dispatch(const char *cmd) {
    skip_ws(&cmd);
    if (!*cmd) return;

    if (streq(cmd, "help") || streq(cmd, "?")) { cmd_help(); return; }
    if (streq(cmd, "version") || streq(cmd, "uname")) {
        char buf[64];
        if (vfs_read("version", buf, 64) > 0) arch_write(buf);
        else arch_write("CIOS 0.7.0\n");
        return;
    }
    if (streq(cmd, "ls")) {
        char buf[512];
        vfs_list(buf, 512);
        arch_write(buf);
        return;
    }
    if (starts(cmd, "cat ")) {
        const char *path = cmd + 4;
        skip_ws(&path);
        char buf[512];
        if (vfs_read(path, buf, 512) < 0)
            arch_write("cat: not found\n");
        else
            arch_write(buf);
        return;
    }
    if (streq(cmd, "ps")) { proc_report();
    {
        int child = proc_fork();
        if (child > 0) {
            struct proc *c = proc_find(child);
            if (c) {
                int saved = proc_getpid();
                proc_set_current(child);
                c->state = PROC_RUNNING;
                proc_set_fg(child);
                extern int proc_exec(const char *path);
                if (proc_exec("bin/hello") < 0)
                    proc_exit(127);
                proc_set_current(saved);
            }
            int st = 0;
            proc_wait(&st);
            proc_set_fg(1);
        }
    }

    /* 0.29 second hello — must not #GP */
    {
        int child = proc_fork();
        if (child > 0) {
            struct proc *c = proc_find(child);
            if (c) {
                int saved = proc_getpid();
                proc_set_current(child);
                c->state = PROC_RUNNING;
                proc_set_fg(child);
                extern int proc_exec(const char *path);
                if (proc_exec("bin/hello") < 0)
                    proc_exit(127);
                proc_set_current(saved);
            }
            int st = 0;
            proc_wait(&st);
            proc_set_fg(1);
        }
    }
 return; }
    if (streq(cmd, "pid")) {
        arch_write("pid=");
        write_dec((uint64_t)proc_getpid());
        arch_write("\n");
        return;
    }

    if (streq(cmd, "uptime")) {
        uint64_t t = arch_timer_ticks();
        arch_write("uptime ticks=");
        write_dec(t);
        arch_write("\n");
        return;
    }
    if (starts(cmd, "sleep ")) {
        const char *p = cmd + 6;
        while (*p == ' ') p++;
        uint64_t sec = 0;
        while (*p >= '0' && *p <= '9') { sec = sec * 10 + (uint64_t)(*p - '0'); p++; }
        if (sec > 100) sec = 100;
        uint64_t ticks = sec * 100;
        uint64_t start = arch_timer_ticks();
        while (arch_timer_ticks() - start < ticks) {
#if defined(__x86_64__) || defined(__amd64__)
            __asm__ volatile ("hlt");
#elif defined(__aarch64__)
            __asm__ volatile ("wfe");
#else
            __asm__ volatile ("wfi");
#endif
        }
        return;
    }

    if (streq(cmd, "ticks")) {
        arch_write("ticks=");
        write_dec(arch_timer_ticks());
        arch_write("\n");
        return;
    }
    if (starts(cmd, "echo ")) {
        arch_write(cmd + 5);
        arch_write("\n");
        return;
    }
    if (streq(cmd, "ping") || starts(cmd, "ping ")) {
        uint32_t ip = netcfg_gw();
        icmp_ping(ip, 3);
        return;
    }
    if (streq(cmd, "udp") || streq(cmd, "dns") || starts(cmd, "dns ")) {
        const char *name = "example.com";
        if (starts(cmd, "dns ")) {
            name = cmd + 4;
            while (*name == ' ') name++;
            if (!*name) name = "example.com";
        }
        udp_dns_test(name);
        net_report();
        return;
    }
    if (streq(cmd, "dhcp")) {
        dhcp_discover();
        return;
    }
    if (streq(cmd, "netcfg")) {
        netcfg_report();
        dhcp_report();
        return;
    }
    if (streq(cmd, "arp")) { arp_cache_show(); return; }
    if (streq(cmd, "arping") || starts(cmd, "arping ")) {
        uint32_t ip = netcfg_gw();
        uint8_t mac[6];
        arch_write("ARP resolve gateway ");
        arp_print_ip(ip);
        arch_write("\n");
        if (arp_resolve(ip, mac) == 0) {
            arch_write("ARP OK\n");
            arp_cache_show();
        } else {
            arch_write("ARP FAIL\n");
        }
        net_report();
        return;
    }
    if (streq(cmd, "net")) { net_report(); return; }
    if (streq(cmd, "netrecv")) {
        uint8_t buf[1600];
        int n = net_recv(buf, sizeof(buf));
        if (n <= 0) arch_write("netrecv: empty\n");
        else {
            arch_write("netrecv: ");
            /* print length via net_report last */
            net_report();
        }
        return;
    }
    if (streq(cmd, "netrx")) {
        net_rx_test();
        net_report();
        return;
    }
    if (streq(cmd, "netsend")) {
        arch_write(net_send_test() == 0 ? "netsend OK\n" : "netsend FAIL\n");
        net_report();
        return;
    }
    if (streq(cmd, "disk")) { block_report(); diskfs_report(); return; }
    if (streq(cmd, "mount")) {
        arch_write(diskfs_mount() == 0 ? "mount OK\n" : "mount FAIL\n");
        return;
    }
    if (streq(cmd, "sync")) {
        arch_write(diskfs_sync() == 0 ? "sync OK\n" : "sync FAIL\n");
        return;
    }
    if (streq(cmd, "format")) {
        arch_write(diskfs_format() == 0 ? "format OK\n" : "format FAIL\n");
        return;
    }
    if (streq(cmd, "exit")) {
        syscall_dispatch(SYS_EXIT, 0, 0, 0);
        return;
    }

    arch_write("unknown: ");
    arch_write(cmd);
    arch_write("\n");
}

/* Blocking read of one character (waits) */
static int read_char_blocking(void) {
    for (;;) {
        int c = arch_getchar();
        if (c) return c;
        arch_idle();
    }
}

void shell_port_run(void) {
    char line[LINE_MAX];
    arch_write("\nCIOS portable shell  (type help)\n");

    for (;;) {
        arch_write("cios> ");
        int len = 0;
        for (;;) {
            int c = read_char_blocking();
            if (c == '\r') c = '\n';
            if (c == '\n') {
                arch_write("\n");
                line[len] = 0;
                break;
            }
            if (c == '\b' || c == 127) {
                if (len > 0) {
                    len--;
                    arch_write("\b \b");
                }
                continue;
            }
            if (len < LINE_MAX - 1 && c >= 32) {
                line[len++] = (char)c;
                char ch[2] = { (char)c, 0 };
                arch_write(ch);
            }
        }
        dispatch(line);
    }
}

/* Non-interactive demo: run a fixed script (for headless CI) */
void shell_port_demo(void) {
    extern void evolve_report(void);
    extern int evolve_apply_path(const char *p);
    extern int evolve_commit(void);

    arch_write("\n--- shell demo (non-interactive) ---\n");
    dispatch("version");
    evolve_apply_path("update.pkg");
        {
            extern int evolve_install_path(const char *path);
            evolve_install_path("demo_install.pkg");
            extern void evolve_boot_report(void);
            evolve_boot_report();
            /* stage a tiny boot image from package note */
            static uint8_t bootimg[64];
            for (int i = 0; i < 64; i++) bootimg[i] = (uint8_t)(0x90 + (i & 7));
            extern int evolve_boot_stage(const void *img, uint32_t len);
            extern int evolve_boot_commit(void);
            evolve_boot_stage(bootimg, 64);
            evolve_boot_commit();
            evolve_boot_report();
        } /* 0.29 */
    evolve_commit();
    evolve_report();
    {
        extern int evolve_apply_path(const char *path);
        /* Headless demo: use VFS package; full TFTP needs host tftpd */
        evolve_apply_path("update.pkg");
        evolve_report();
    }
    {
        extern int proc_fork(void);
        extern int proc_wait(int *);
        extern void proc_exit(int);
        extern void proc_set_current(int);
        extern struct proc *proc_find(int);
        extern void proc_report(void);
        int child = proc_fork();
        if (child > 0) {
            struct proc *c = proc_find(child);
            if (c) {
                int saved = proc_getpid();
                proc_set_current(child);
                c->state = PROC_RUNNING;
                proc_exit(42);
                proc_set_current(saved);
            }
            int st = 0;
            proc_wait(&st);
            proc_report();
        }
    }
    dispatch("ls");
    dispatch("cat hello.txt");
    dispatch("cat motd");
    dispatch("ps");
    dispatch("pid");
    dispatch("ticks");
    arch_write("--- demo done ---\n");
}
