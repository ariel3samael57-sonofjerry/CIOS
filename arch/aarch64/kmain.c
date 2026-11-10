#include <stdint.h>
#include "../../kernel/include/arch_hal.h"
#include "../../kernel/include/proc.h"
#include "../../kernel/include/syscall.h"
#include "../../kernel/include/vfs.h"
#include "../../kernel/include/block.h"
#include "../../kernel/include/diskfs.h"
#include "../../kernel/include/net.h"
#include "../../kernel/include/arp.h"
#include "../../kernel/include/ipv4.h"
#include "../../kernel/include/udp.h"
#include "../../kernel/include/dhcp.h"
#include "../../kernel/include/netcfg.h"

void kmain(void) {
    arch_console_init();
    {
        extern int arch_fb_init(void);
        arch_fb_init();
    }
    arch_write("\n========================================\n");
    arch_write("  CIOS 0.33.0 — ");
    arch_write(arch_name());
    arch_write("\n========================================\n\n");

    arch_cpu_init();
    pmm_portable_init();
    pmm_portable_report();
    arch_write("PMM self-test: ");
    arch_write(pmm_portable_selftest() ? "OK\n" : "FAIL\n");

    arch_timer_init(100);
    arch_cpu_report();

    proc_init();
    vfs_init();
    {
        extern void fd_init(void);
        fd_init();
    }
    arch_write("VFS: OK (ramfs)\n");

    if (block_init() == 0) {
        block_report();
        if (diskfs_mount() == 0)
            arch_write("diskfs: OK\n");
        else
            arch_write("diskfs: mount failed\n");
    } else {
        arch_write("block: no virtio-blk (attach -drive if=virtio)\n");
    }

    if (net_init() == 0) {
        net_report();
        if (net_send_test() == 0)
            arch_write("net: test frame TX OK\n");
        else
            arch_write("net: test frame TX failed\n");
        net_rx_test();
        netcfg_init();
        arp_init();
        ipv4_init();
        udp_init();
        dhcp_init();
        arch_write("DHCP: discover\n");
        if (dhcp_discover() == 0)
            arch_write("dhcp: OK\n");
        else
            arch_write("dhcp: FAIL (using defaults)\n");
        {
            uint8_t mac[6];
            if (arp_resolve(netcfg_gw(), mac) == 0)
                arch_write("ARP: gateway resolved\n");
            else
                arch_write("ARP: gateway unresolved\n");
            arp_cache_show();
        }
        arch_write("ICMP: ping gateway\n");
        {
            int r = icmp_ping(netcfg_gw(), 3);
            if (r > 0) arch_write("ping: OK\n");
            else arch_write("ping: FAIL\n");
        }
        arch_write("UDP/DNS: query example.com\n");
        {
            int r = udp_dns_test("example.com");
            if (r) arch_write("dns: OK\n");
            else arch_write("dns: FAIL (or no reply under SLIRP)\n");
        }
        net_report();
        netcfg_report();
    } else {
        arch_write("net: no virtio-net\n");
    }

    /* Interactive if UART input available, else demo */
    {
        extern void aarch64_user_demo(void);
        aarch64_user_demo(); /* asm payload still for regression */
        extern int elf_exec(const char *path);
        arch_write("ELF: exec bin/hello\n");
        if (elf_exec("bin/hello") < 0)
            arch_write("ELF: exec bin/hello failed\n");
        else
            arch_write("ELF: bin/hello returned\n");
    }

    arch_write("Shell: demo then idle (send keys for interactive)\n");
    shell_port_demo();

    /* Brief interactive window: drain a few lines if any input */
    arch_write("cios> (interactive — type help, or wait)\n");
    {
        /* Run interactive shell — blocks on UART */
        shell_port_run();
    }
    arch_halt();
}
