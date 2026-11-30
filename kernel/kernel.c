#include "include/kernel.h"
#include "include/observe.h"
#include "include/policy.h"
#include "include/agent.h"
#include "include/journal.h"
#include "include/service.h"
#include "include/learn.h"
#include "include/display.h"
#include "include/tcp.h"
#include "include/socket.h"
#include "include/recover.h"
#include "include/a11y.h"
#include "include/shm.h"
#include "include/eventfd.h"

static void cpu_halt(void) {
    for (;;) __asm__ volatile ("hlt");
}

void kernel_main(uint32_t magic, uint64_t mb2_info) {
    console_clear();
    /* Before the first journal_log, so "multiboot2 ok" stays in the ring. */
    journal_init();
    console_write("CIOS ");
    console_write(CIOS_VERSION);
    console_write("\n");
    console_write("=====================\n\n");

    if (magic != 0x36d76289) {
        console_write("Bad magic\n");
        kernel_panic("not Multiboot2");
    }
    console_write("Multiboot2: OK\n");
    journal_log(JRN_INFO, "multiboot2 ok");
    mb2_parse(mb2_info);
    {
        const char *cmd = mb2_cmdline();
        if (cmd && cmd[0]) {
            console_write("Cmdline: ");
            console_write(cmd);
            console_write("\n");
        }
    }

    console_write("Arch: ");
    console_write(CIOS_ARCH);
    console_write(" (amd64)\n");
    console_write("Build slot: ");
    console_write(aios_build_slot_name());
    console_write("\n");


    cpu_init();
    cpu_report();

    fb_init(mb2_info);

    gdt_init();
    console_write("GDT: OK\n");
    idt_init();
    console_write("IDT: OK\n");
    gdt_load_tss();
    console_write("TSS: OK\n");
    pit_init(100);
    console_write("PIT: OK\n");
    console_write("M2: timer IRQ -> sched_tick\n");
    sched_init();
    console_write("sched: init OK\n");
    proc_init();
    damage_init();
    observe_init();
    policy_init();
    agent_init();
    service_init();
    service_boot_defaults();
    service_load_units();
    recover_boot();
    service_apply_units();
    learn_init();
    display_init();
    a11y_init();
    shm_init();
    eventfd_init();
    learn_sample();
    journal_log(JRN_INFO, "phase T learn online");
    learn_update();
    learn_export(LEARN_BLOB_PATH);
    console_write("proc: OK (init pid=1)\n");
    {
        int c = proc_spawn("kworker");
        console_write("proc: spawn kworker pid=");
        console_write_dec((uint64_t)(int64_t)c);
        console_write(c > 0 ? " OK\n" : " FAIL\n");
        console_write("M3: syscalls exit/write/yield/getticks/getpid/spawn\n");
    }

    pmm_init(mb2_info);
    console_write("PMM: OK\n");
    pmm_report();
    /* M1: also exercise portable PMM over HAL mem regions */
    pmm_portable_init();
    console_write("PMM-portable self-test: ");
    console_write(pmm_portable_selftest() ? "OK\n" : "FAIL\n");

    fb_map();
    fb_report();

    vfs_init();
    console_write("VFS: OK (ramfs)\n");
    {
        extern void fd_init(void);
        fd_init();
    }
    console_write("fd: OK\n");
    {
        extern void evolve_init(void);
        evolve_init();
        {
            extern void evolve_boot_set_active(char slot);
            char slot = mb2_boot_slot();
            if (slot)
                evolve_boot_set_active(slot);
        }
        {
            extern void evolve_boot_report(void);
            evolve_boot_report();
        }
    }


    /* Phase C: block device + AIFS mount (init from disk) */
    if (block_init() == 0) {
        block_report();
        if (diskfs_mount() == 0)
            console_write("diskfs: OK (init from disk)\n");
        else
            console_write("diskfs: mount failed\n");
    } else {
        console_write("block: no nvme or virtio-blk\n");
    }

    {
        extern int net_init(void);
        extern void net_report(void);
        extern int net_send_test(void);
        extern void netcfg_init(void);
        extern void arp_init(void);
        extern void ipv4_init(void);
        extern void ipv6_init(void);
        extern void udp_init(void);
        extern void dhcp_init(void);
        extern int dhcp_discover(void);
        extern int arp_resolve(uint32_t ip, uint8_t mac[6]);
        extern uint32_t netcfg_gw(void);
        extern int icmp_ping(uint32_t dst_ip, int count);
        extern int udp_dns_test(const char *name);
        extern void netcfg_report(void);
        extern void arp_cache_show(void);
        if (net_init() == 0) {
            net_report();
            if (net_send_test() == 0)
                console_write("net: test frame TX OK\n");
            netcfg_init();
            arp_init();
            ipv4_init();
            ipv6_init();
    tcp_init();
    sock_init();
            udp_init();
            dhcp_init();
            console_write("DHCP: discover\n");
            if (dhcp_discover() == 0)
                console_write("dhcp: OK\n");
            else
                console_write("dhcp: FAIL (using defaults)\n");
            {
                uint8_t mac[6];
                if (arp_resolve(netcfg_gw(), mac) == 0)
                    console_write("ARP: gateway resolved\n");
                else
                    console_write("ARP: gateway unresolved\n");
                arp_cache_show();
            }
            console_write("ICMP: ping gateway\n");
            {
                int r = icmp_ping(netcfg_gw(), 2);
                if (r > 0) console_write("ping: OK\n");
                else console_write("ping: FAIL (or no reply under SLIRP)\n");
            }
            console_write("UDP/DNS: query example.com\n");
            {
                int r = udp_dns_test("example.com");
                if (r) console_write("dns: OK\n");
                else console_write("dns: FAIL (or no reply under SLIRP)\n");
            }
            net_report();
            netcfg_report();
        } else {
            console_write("net: no virtio-net\n");
        }
    }

    if (fb_active()) {
        fb_clear(0x1A1B26);
        fb_fill_rect(0, 0, (int)fb_width(), 40, 0x24283B);
        fb_draw_string(16, 14, "CIOS 0.99.0 — booting", 0x7AA2F7, 0x24283B);
        fb_draw_string(16, 60, "Framebuffer online", 0x9ECE6A, 0x1A1B26);
        fb_draw_string(16, 80, "Starting desktop…", 0xC0CAF5, 0x1A1B26);
    }

    /* cios-cc self-test */
    {
        const char *prog =
            "int i;\nint sum;\nsum = 0;\ni = 1;\n"
            "while (i <= 10) {\n  sum = sum + i;\n  i = i + 1;\n}\n"
            "print(sum);\nreturn sum;\n";
        console_write("\ncc self-test: ");
        if (cc_compile(prog) < 0) {
            console_write("FAIL ");
            console_write(cc_error());
            console_write("\n");
        } else {
            int64_t r = cc_run();
            console_write(r == 55 ? "OK (55)\n" : "FAIL\n");
        }
    }

    console_write("\nInit complete.\n");
    if (fb_active()) {
        fb_clear(0x1A1B26);
        fb_draw_string(20, 20, "CIOS 0.99.0", 0x7AA2F7, 0x1A1B26);
        fb_draw_string(20, 40, "Launching desktop session…", 0xC0CAF5, 0x1A1B26);
        console_write("FB splash drawn (type gui)\n");
    }

    /* P1b: skip heavy shell_port_demo (fork/evolve) before GUI — it corrupted state */
    {
        const char *cmd = mb2_cmdline();
        int will_gui = fb_active();
        int skip_gui = 0;
        if (cmd) {
            const char *s = cmd;
            while (*s) {
                /* accept aios.gui=0 or cios.gui=0 */
                if ((s[0]=='c'||s[0]=='a')&&s[1]=='i'&&s[2]=='o'&&s[3]=='s'&&
                    s[4]=='.'&&s[5]=='g'&&s[6]=='u'&&s[7]=='i'&&
                    s[8]=='='&&s[9]=='0') {
                    skip_gui = 1;
                    break;
                }
                s++;
            }
        }
        /* Start preemptive scheduling just before user code runs:
         * without this, fork-child threads are created but never
         * scheduled (sched_enabled stays 0). */
        sched_start();
        console_write("sched: started\n");
        if (will_gui && !skip_gui) {
            console_write("U: display server session\n");
            {
                extern int elf_exec(const char *path);
                /* Prefer userspace compositor as exclusive display server */
                display_claim(2); /* DISP_USER — will re-claim inside client */
                int r = elf_exec("bin/compositor");
                if (r < 0) {
                    console_write("U: compositor failed — try init\n");
                    r = elf_exec("bin/init");
                }
                if (r < 0) {
                    console_write("U: userspace display failed — kernel GUI\n");
                    display_release();
                    display_claim(1); /* DISP_KERNEL */
                    gui_run();
                    display_release();
                } else {
                    console_write("U: userspace display session ended\n");
                    display_release();
                }
            }
            console_write("GUI: falling back to shell\n");
        } else {
            shell_port_demo();
            if (!will_gui)
                console_write("GUI: no framebuffer — text shell only\n");
            else
                console_write("GUI: skipped (cios.gui=0)\n");
        }
    }

    recover_mark_clean();
    console_write("Starting full shell (type help).\n");
    shell_run();
    cpu_halt();
}
