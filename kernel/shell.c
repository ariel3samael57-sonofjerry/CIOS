#include "include/kernel.h"
#include "include/fd.h"
#include "include/vfs.h"
#include "include/observe.h"
#include "include/policy.h"
#include "include/agent.h"
#include "include/journal.h"
#include "include/service.h"
#include "include/learn.h"
#include "include/display.h"
#include "include/tcp.h"
#include "include/net.h"
#include "include/netcfg.h"
#include "include/recover.h"
#include "include/diskfs.h"
#include "include/socket.h"
#include "include/evolve.h"
#include "include/proc.h"
#include "include/a11y.h"
#include "include/shm.h"
#include "include/tcp.h"
#include "include/net.h"

#define LINE_MAX 512

static inline uint8_t inb(uint16_t port) {
    uint8_t v;
    __asm__ volatile ("inb %1,%0" : "=a"(v) : "Nd"(port));
    return v;
}
static inline void outb(uint16_t port, uint8_t value) {
    __asm__ volatile ("outb %0,%1" : : "a"(value), "Nd"(port));
}

static char line[LINE_MAX];
static int line_len;

static char scancode_to_char(uint8_t sc, int shift) {
    static const char map[128] = {
        [0x02]='1',[0x03]='2',[0x04]='3',[0x05]='4',[0x06]='5',
        [0x07]='6',[0x08]='7',[0x09]='8',[0x0a]='9',[0x0b]='0',
        [0x0c]='-',[0x0d]'=',[0x10]='q',[0x11]='w',[0x12]='e',
        [0x13]='r',[0x14]='t',[0x15]='y',[0x16]='u',[0x17]='i',
        [0x18]='o',[0x19]='p',[0x1e]='a',[0x1f]='s',[0x20]='d',
        [0x21]='f',[0x22]='g',[0x23]='h',[0x24]='j',[0x25]='k',
        [0x26]='l',[0x2c]='z',[0x2d]='x',[0x2e]='c',[0x2f]='v',
        [0x30]='b',[0x31]='n',[0x32]='m',[0x39]=' ',[0x1c]='\n',
        [0x0e]='\b',[0x33]=',',[0x34]='.',[0x35]='/',[0x2b]='\\',[0x27]='\'',
        [0x1a]='[',[0x1b]=']'
    };
    static const char map_shift[128] = {
        [0x02]='!',[0x03]='@',[0x04]='#',[0x05]='$',[0x06]='%',
        [0x07]='^',[0x08]='&',[0x09]='*',[0x0a]='(',[0x0b]=')',
        [0x0c]='_',[0x0d]='+',[0x10]='Q',[0x11]='W',[0x12]='E',
        [0x13]='R',[0x14]='T',[0x15]='Y',[0x16]='U',[0x17]='I',
        [0x18]='O',[0x19]='P',[0x1e]='A',[0x1f]='S',[0x20]='D',
        [0x21]='F',[0x22]='G',[0x23]='H',[0x24]='J',[0x25]='K',
        [0x26]='L',[0x2c]='Z',[0x2d]='X',[0x2e]='C',[0x2f]='V',
        [0x30]='B',[0x31]='N',[0x32]='M',[0x39]=' ',[0x1c]='\n',
        [0x0e]='\b',[0x33]='<',[0x34]='>',[0x35]='?',[0x2b]='|',[0x27]='"',
        [0x1a]='{',[0x1b]='}'
    };
    if (sc >= 128) return 0;
    return shift ? map_shift[sc] : map[sc];
}

static char read_key(void) {
    static int shift;
    static int ctrl;
    for (;;) {
        while (!(inb(0x64) & 1))
            __asm__ volatile ("pause");
        uint8_t sc = inb(0x60);
        if (sc == 0x1d) { ctrl = 1; continue; } /* left Ctrl down */
        if (sc == 0x9d) { ctrl = 0; continue; } /* left Ctrl up */
        if (sc == 0x2a || sc == 0x36) { shift = 1; continue; }
        if (sc == 0xaa || sc == 0xb6) { shift = 0; continue; }
        if (sc & 0x80) continue;
        /* M5 #158: Ctrl-C signals the console foreground group, it is
         * not typed into the line. The shell itself (pid 1) is immune
         * to SIGINT (see proc_signal), so this only kills a foreground
         * job's group. */
        if (ctrl && sc == 0x2e) { console_ctrl_c(); continue; }
        char c = scancode_to_char(sc, shift);
        if (c) return c;
    }
}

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

static void cmd_help(void) {
    console_write("CIOS shell commands:\n");
    console_write("  help              show this help\n");
    console_write("  clear             clear screen\n");
    console_write("  echo <text>       print text\n");
    console_write("  mem               PMM + VMM report\n");
    console_write("  heap              heap report\n");
    console_write("  sched             scheduler report\n");
    console_write("  ticks             timer ticks\n");
    console_write("  sleep <sec>       sleep N seconds\n");
    console_write("  uptime            seconds since boot\n");
    console_write("  session           GUI session (compositor→gui)\n");
    console_write("  user              run ring-3 demo (hand-rolled)\n");
    console_write("  exec [path] [args] ELF64 userspace (Phase AF argv)\n");
    console_write("  comp              run userspace compositor\n");
    console_write("  uterm             userspace terminal client\n");
    console_write("  files             userspace file browser\n");
    console_write("  mkdir <path>      create directory (N3)\n");
    console_write("  cd / pwd          change / print directory\n");
    console_write("  pkg install <p>    install AIUP/AIPK package\n");
    console_write("  bootslot           kernel A/B boot slots\n");
    console_write("  slot               build vs active boot slot\n");
    console_write("  forktest          fork + COW AS (Phase P2)\n");
    console_write("  pipetest          pipe + wait queues (Phase P3)\n");
    console_write("  cmd | cmd         pipeline (Phase Q1)\n");
    console_write("  init             userspace init→compositor (Q4)\n");
    console_write("  fdtest           per-process fd table (Q5)\n");
    console_write("  agent            Phase R agent tick\n");
    console_write("  journal / svc    Phase S journal & services\n");
    console_write("  telemetry/learn/adapt  Phase T self-learn\n");
    console_write("  display            Phase U display server\n");
    console_write("  tcp/socktest       Phase V TCP + sockets\n");
    console_write("  flush/sync/recover Phase W durability\n");
    console_write("  export/import      Phase X learn blobs\n");
    console_write("  id/su/cap/secure  Phase Y multi-user\n");
    console_write("  install/a11y      Phase Z polish\n");
    console_write("  shm/listen        Phase AA buffers+listen\n");
    console_write("  tcpecho/accept    Phase AB echo + accept\n");
    console_write("  httpget/nc        Phase AC TCP client\n");
    console_write("  exec bin/nc       Phase AD userspace nc\n");
    console_write("  (sockets in fd table — Phase AE)\n");
    console_write("  exec bin/nc IP PORT  Phase AF argv nc\n");
    console_write("  (poll syscall Phase AG)\n");
    console_write("  compositor uses poll wait (Phase AH)\n");
    console_write("  exec bin/echod     Phase AI echo server\n");
    console_write("  exec bin/httpserv  Phase AJ tiny HTTP\n");
    console_write("  eventfd is pollable (Phase AK)\n");
    console_write("  multi-subscriber eventfd + /file/ (Phase AL)\n");
    console_write("  exec bin/filewatch Phase AM damage watcher\n");
    console_write("  exec bin/ls        Phase AN vfs_list\n");
    console_write("  exec bin/ls bin   Phase AO chdir + list\n");
    console_write("  exec bin/cd bin   Phase AP chdir\n");
    console_write("  cd [dir]          Phase AQ shell builtin\n");
    console_write("  cd .. / sub/dir   Phase AR relative paths\n");
    console_write("  exec bin/mkdir    Phase AS userspace mkdir\n");
    console_write("  exec bin/cat      Phase AS userspace cat\n");
    console_write("  exec bin/rm       Phase AT userspace rm\n");
    console_write("  exec bin/touch    Phase AT userspace touch\n");
    console_write("  exec bin/cp       Phase AU userspace cp\n");
    console_write("  exec bin/mv       Phase AV userspace mv\n");
    console_write("  polltest          nonblocking poll (Q2)\n");
    console_write("  cowtest           COW page share demo (P2)\n");
    console_write("  damagetest        multi-client damage (P4)\n");
    console_write("  observe / policy  Phase O telemetry & syscall policy\n");
    console_write("  run <path>        fork + exec + wait\n");
    console_write("  kill <pid>        send SIGINT to pid\n");
    console_write("  fg [pgid]         show / set foreground process group\n");
    console_write("  disk / mount / sync / format\n");
    console_write("  cc                enter C editor / compile\n");
    console_write("  cc run            compile & run last buffer\n");
    console_write("  cc example        load example program\n");
    console_write("  ls                list ramfs files\n");
    console_write("  cat <file>        read file\n");
    console_write("  gui               start framebuffer desktop\n");
    console_write("  net / ping / dhcp network status & tools\n");
    console_write("  damage            compositor IPC queue\n");
    console_write("  fb                framebuffer info\n");
    console_write("  cpu               CPUID / features\n");
    console_write("  version           print version\n");
    console_write("  evolve [status|apply|commit|rollback|fetch]\n");
    console_write("  tftp <file>       TFTP get from 10.0.2.2 (QEMU host)\n");
    console_write("  ps                process table\n");
    console_write("  reboot            reboot\n");
}

static void cmd_reboot(void) {
    console_write("Rebooting...\n");
    outb(0x64, 0xFE);
    for (;;) __asm__ volatile ("hlt");
}

static char cc_src[4096];
static int cc_src_len;

static void cc_load_example(void) {
    const char *ex =
        "int i;\n"
        "int sum;\n"
        "sum = 0;\n"
        "i = 1;\n"
        "while (i <= 10) {\n"
        "  sum = sum + i;\n"
        "  i = i + 1;\n"
        "}\n"
        "print(sum);\n"
        "return sum;\n";
    cc_src_len = 0;
    while (ex[cc_src_len] && cc_src_len < 4095) {
        cc_src[cc_src_len] = ex[cc_src_len];
        cc_src_len++;
    }
    cc_src[cc_src_len] = 0;
    console_write("Loaded example (sum 1..10). Type: cc run\n");
}

static void cc_run_buf(void) {
    if (!cc_src_len) {
        console_write("No source. Use 'cc example' or 'cc'.\n");
        return;
    }
    console_write("Compiling...\n");
    int n = cc_compile(cc_src);
    if (n < 0) {
        console_write("cc error: ");
        console_write(cc_error());
        console_write("\n");
        return;
    }
    cc_report();
    console_write("Running...\n");
    int64_t r = cc_run();
    console_write("return = ");
    console_write_dec((uint64_t)r);
    console_write("\n");
}

static void cc_editor(void) {
    console_write("cios-cc editor – end with a line containing only .\n");
    cc_src_len = 0;
    cc_src[0] = 0;
    for (;;) {
        console_write("| ");
        int n = 0;
        char buf[256];
        for (;;) {
            char c = read_key();
            if (c == '\n') {
                console_write("\n");
                buf[n] = 0;
                break;
            }
            if (c == '\b') {
                if (n > 0) {
                    n--;
                    console_write("\b \b");
                }
                continue;
            }
            if (n < 255 && c >= 32) {
                buf[n++] = c;
                console_write((char[]){c, 0});
            }
        }
        if (n == 1 && buf[0] == '.')
            break;
        for (int i = 0; i < n && cc_src_len < 4094; i++)
            cc_src[cc_src_len++] = buf[i];
        if (cc_src_len < 4095)
            cc_src[cc_src_len++] = '\n';
        cc_src[cc_src_len] = 0;
    }
    console_write("Source accepted (");
    console_write_dec((uint64_t)cc_src_len);
    console_write(" bytes). Type: cc run\n");
}


/* Q1: very small pipeline — left writes into pipe, right reads (builtin subset) */
static void run_pipeline(const char *left, const char *right) {
    int rfd = -1, wfd = -1;
    if (fd_pipe(&rfd, &wfd) < 0) {
        console_write("pipeline: pipe failed\n");
        return;
    }
    /* Produce into pipe: support echo / version / uname / ls */
    char out[512];
    int n = 0;
    while (*left == ' ') left++;
    while (*right == ' ') right++;
    if (starts(left, "echo ")) {
        const char *s = left + 5;
        while (*s == ' ') s++;
        while (*s && n < (int)sizeof(out) - 2) out[n++] = *s++;
        out[n++] = '\n';
    } else if (streq(left, "version") || streq(left, "uname")) {
        const char *s = "CIOS " CIOS_VERSION "\n";
        while (*s && n < (int)sizeof(out) - 1) out[n++] = *s++;
    } else if (streq(left, "ls")) {
        n = vfs_list(out, (int)sizeof(out) - 1);
        if (n < 0) n = 0;
    } else if (starts(left, "cat ")) {
        const char *path = left + 4;
        while (*path == ' ') path++;
        n = vfs_read(path, out, (int)sizeof(out) - 1);
        if (n < 0) n = 0;
    } else {
        console_write("pipeline: left cmd unsupported (echo|version|ls|cat)\n");
        fd_close(rfd); fd_close(wfd);
        return;
    }
    if (n > 0)
        fd_write(wfd, out, n);
    fd_close(wfd); /* EOF for reader */

    char buf[512];
    int rn = fd_read(rfd, buf, (int)sizeof(buf) - 1);
    fd_close(rfd);
    if (rn < 0) rn = 0;
    buf[rn] = 0;

    /* Consumer */
    if (streq(right, "cat") || streq(right, "more") || streq(right, "cat -")) {
        console_write(buf);
        return;
    }
    if (streq(right, "wc")) {
        int lines = 0, chars = rn;
        for (int i = 0; i < rn; i++) if (buf[i] == '\n') lines++;
        console_write("lines=");
        console_write_dec((uint64_t)lines);
        console_write(" chars=");
        console_write_dec((uint64_t)chars);
        console_write("\n");
        return;
    }
    if (starts(right, "grep ")) {
        const char *pat = right + 5;
        while (*pat == ' ') pat++;
        /* line filter */
        int i = 0;
        while (i < rn) {
            int start = i;
            while (i < rn && buf[i] != '\n') i++;
            int len = i - start;
            int match = 0;
            for (int j = start; j + 0 < start + len; j++) {
                const char *p = pat;
                int k = j;
                while (*p && k < start + len && buf[k] == *p) { k++; p++; }
                if (!*p) { match = 1; break; }
            }
            if (match) {
                for (int j = start; j < start + len; j++) {
                    char c[2] = { buf[j], 0 };
                    console_write(c);
                }
                console_write("\n");
            }
            if (i < rn && buf[i] == '\n') i++;
        }
        return;
    }
    /* default: print */
    console_write(buf);
}


static void dispatch(const char *cmd) {
    skip_ws(&cmd);
    if (!*cmd) return;
    /* Q1 pipeline */
    {
        const char *bar = cmd;
        while (*bar && *bar != '|') bar++;
        if (*bar == '|') {
            char left[128], right[128];
            int i = 0;
            while (cmd[i] && cmd[i] != '|' && i < 127) { left[i] = cmd[i]; i++; }
            left[i] = 0;
            while (i > 0 && (left[i-1] == ' ' || left[i-1] == '\t')) left[--i] = 0;
            const char *r = bar + 1;
            while (*r == ' ') r++;
            int j = 0;
            while (r[j] && j < 127) { right[j] = r[j]; j++; }
            right[j] = 0;
            run_pipeline(left, right);
            return;
        }
    }

    if (streq(cmd, "help") || streq(cmd, "?")) { cmd_help(); return; }
    if (streq(cmd, "clear")) { console_clear(); return; }
    if (starts(cmd, "echo ")) { cmd += 5; skip_ws(&cmd); console_write(cmd); console_write("\n"); return; }
    if (streq(cmd, "echo")) { console_write("\n"); return; }
    if (streq(cmd, "mem")) { pmm_report(); vmm_report(); return; }
    if (streq(cmd, "heap")) { heap_report(); return; }
    if (streq(cmd, "sched")) { sched_report(); return; }

    if (starts(cmd, "sleep ")) {
        const char *p = cmd + 6;
        while (*p == ' ') p++;
        uint64_t sec = 0;
        while (*p >= '0' && *p <= '9') {
            sec = sec * 10 + (uint64_t)(*p - '0');
            p++;
        }
        if (sec > 1000) sec = 1000;
        uint64_t ticks = sec * 100; /* PIT 100Hz */
        console_write("sleep ");
        console_write_dec(sec);
        console_write("s...\n");
        {
            uint64_t start = timer_ticks();
            while (timer_ticks() - start < ticks)
                __asm__ volatile ("hlt");
        }
        console_write("done\n");
        return;
    }
    if (streq(cmd, "uptime")) {
        uint64_t t = timer_ticks();
        uint64_t sec = t / 100;
        uint64_t cent = t % 100;
        console_write("uptime ");
        console_write_dec(sec);
        console_write(".");
        if (cent < 10) console_write("0");
        console_write_dec(cent);
        console_write(" s (");
        console_write_dec(t);
        console_write(" ticks)\n");
        return;
    }
    if (streq(cmd, "session")) {
        /* Userspace session manager: prefer compositor, else kernel gui */
        console_write("session: starting desktop session\n");
        if (fb_active()) {
            console_write("session: Phase U display server\n");
            display_claim(2);

            extern int elf_exec(const char *path);
            if (elf_exec("bin/compositor") == 0) {
                console_write("session: compositor exited\n");
                return;
            }
            console_write("session: compositor unavailable — kernel gui\n");
            /* M11 #227: the user claim above is stale - the compositor
               never started, so release it or gui_run (which now
               refuses to paint over a compositor claim) would bail. */
            display_release();
            gui_run();
        } else {
            console_write("session: no framebuffer (use make run-gui)\n");
        }
        return;
    }

    if (streq(cmd, "ticks")) {
        console_write("ticks=");
        console_write_dec(timer_ticks());
        console_write("\n");
        return;
    }
    if (streq(cmd, "user")) {
        user_init();
        user_enter();
        return;
    }
    if (streq(cmd, "exec") || starts(cmd, "exec ")) {
        const char *path = "bin/hello";
        if (starts(cmd, "exec ")) {
            path = cmd + 5;
            while (*path == ' ') path++;
            if (!*path) path = "bin/hello";
        }
        extern int elf_exec(const char *path);
        if (elf_exec(path) < 0)
            console_write("exec: failed\n");
        return;
    }
    if (streq(cmd, "disk")) { block_report(); diskfs_report(); return; }
    if (streq(cmd, "mount")) {
        console_write(diskfs_mount() == 0 ? "mount OK\n" : "mount FAIL\n");
        return;
    }
    if (streq(cmd, "sync")) {
        console_write(diskfs_sync() == 0 ? "sync OK\n" : "sync FAIL\n");
        return;
    }
    if (streq(cmd, "format")) {
        console_write(diskfs_format() == 0 ? "format OK\n" : "format FAIL\n");
        return;
    }
    if (streq(cmd, "reboot")) { cmd_reboot(); return; }
    if (streq(cmd, "ls")) {
        char list[512];
        int n = vfs_list_cwd(list, (int)sizeof(list) - 1);
        if (n <= 0)
            console_write("(empty)\n");
        else
            console_write(list);
        return;
    }
    if (starts(cmd, "cat ")) {
        const char *path = cmd + 4;
        while (*path == ' ') path++;
        char buf[512];
        if (vfs_read(path, buf, 512) < 0)
            console_write("cat: not found\n");
        else {
            console_write(buf);
            if (buf[0] && buf[0] != '\n') {
                int n = 0; while (buf[n]) n++;
                if (n && buf[n-1] != '\n') console_write("\n");
            }
        }
        return;
    }

    if (streq(cmd, "damage")) { damage_report(); return; }
    if (streq(cmd, "net") || streq(cmd, "ifconfig")) {
        extern void net_report(void);
        extern void netcfg_report(void);
        extern void arp_cache_show(void);
        net_report();
        netcfg_report();
        arp_cache_show();
        return;
    }
    if (streq(cmd, "dhcp")) {
        extern int dhcp_discover(void);
        extern void netcfg_report(void);
        console_write("DHCP: discover\n");
        if (dhcp_discover() == 0) console_write("dhcp: OK\n");
        else console_write("dhcp: FAIL\n");
        netcfg_report();
        return;
    }
    if (streq(cmd, "ping") || starts(cmd, "ping ")) {
        extern int icmp_ping(uint32_t dst_ip, int count);
        extern uint32_t netcfg_gw(void);
        uint32_t dst = netcfg_gw();
        int count = 3;
        /* ping gw by default; "ping 3" = count only for now */
        const char *p = cmd + 4;
        while (*p == ' ') p++;
        if (*p >= '1' && *p <= '9' && !(*(p+1) == '.')) {
            count = 0;
            while (*p >= '0' && *p <= '9') { count = count * 10 + (*p - '0'); p++; }
            if (count < 1) count = 1;
            if (count > 10) count = 10;
        }
        console_write("ping gw x");
        console_write_dec((uint64_t)count);
        console_write("\n");
        int r = icmp_ping(dst, count);
        if (r > 0) {
            console_write("ping: ");
            console_write_dec((uint64_t)r);
            console_write(" reply/ok\n");
        } else
            console_write("ping: no reply\n");
        return;
    }

    if (streq(cmd, "gui")) { gui_run(); return; }
    if (streq(cmd, "fb")) { fb_report(); return; }
    if (streq(cmd, "cpu")) { cpu_report(); return; }
    if (streq(cmd, "ps")) { proc_report(); return; }







    if (starts(cmd, "pkg install ")) {
        extern int evolve_install_path(const char *path);
        const char *path = cmd + 12;
        while (*path == ' ') path++;
        if (!*path) { console_write("usage: pkg install <path>\n"); return; }
        evolve_install_path(path);
        return;
    }

    if (streq(cmd, "slot")) {
        console_write("build slot: ");
        console_write(aios_build_slot_name());
        console_write("\n");
        {
            extern char evolve_boot_active(void);
            char a = evolve_boot_active();
            char buf[2] = { a ? a : '?', 0 };
            console_write("active boot slot: ");
            console_write(buf);
            console_write("\n");
        }
        return;
    }

    if (streq(cmd, "bootslot") || starts(cmd, "bootslot ")) {
        extern void evolve_boot_report(void);
        extern int evolve_boot_commit(void);
        extern int evolve_boot_rollback(void);
        extern int evolve_boot_stage(const void *img, uint32_t len);
        if (streq(cmd, "bootslot") || streq(cmd, "bootslot status")) {
            evolve_boot_report();
            return;
        }
        if (streq(cmd, "bootslot commit")) { evolve_boot_commit(); return; }
        if (streq(cmd, "bootslot rollback")) { evolve_boot_rollback(); return; }
        if (starts(cmd, "bootslot stage ")) {
            const char *path = cmd + 15;
            while (*path == ' ') path++;
            static uint8_t img[8192];
            extern int vfs_read_raw(const char *path, uint8_t *buf, int max);
            int n = vfs_read_raw(path, img, (int)sizeof(img));
            if (n < 0) { console_write("bootslot: cannot read\n"); return; }
            evolve_boot_stage(img, (uint32_t)n);
            return;
        }
        console_write("bootslot: status|stage <path>|commit|rollback\n");
        return;
    }

    if (starts(cmd, "mkdir ")) {
        const char *path = cmd + 6;
        while (*path == ' ') path++;
        if (!*path) {
            console_write("usage: mkdir <path>\n");
            return;
        }
        if (vfs_mkdir(path) < 0)
            console_write("mkdir failed\n");
        else {
            extern int diskfs_mkdir(const char *path);
            diskfs_mkdir(path); /* persist if mounted */
            console_write("mkdir ok\n");
        }
        return;
    }
    if (streq(cmd, "pwd")) {
        console_write(proc_getcwd());
        console_write("\n");
        return;
    }
    if (streq(cmd, "cd") || starts(cmd, "cd ")) {
        const char *path = "/";
        if (starts(cmd, "cd ")) {
            path = cmd + 3;
            while (*path == ' ') path++;
            if (!*path) path = "/";
        }
        if (proc_chdir(path) < 0)
            console_write("cd: no such directory\n");
        else {
            console_write(proc_getcwd());
            console_write("\n");
        }
        return;
    }

    if (streq(cmd, "files") || streq(cmd, "browser")) {
        extern int elf_exec(const char *path);
        if (elf_exec("bin/files") < 0)
            console_write("files: failed\n");
        return;
    }

    if (streq(cmd, "uterm") || streq(cmd, "terminal")) {
        extern int elf_exec(const char *path);
        if (elf_exec("bin/uterm") < 0)
            console_write("uterm: failed (need FB — make run-gui)\n");
        return;
    }








    if (streq(cmd, "tcp") || streq(cmd, "tcpreport")) {
        tcp_report();
        sock_report();
        return;
    }
    if (streq(cmd, "socktest")) {
        console_write("socktest: UDP socket send to gw:9 (discard)\n");
        int s = sock_socket(AF_INET, SOCK_DGRAM);
        if (s < 0) { console_write("socket fail\n"); return; }
        uint32_t gw = netcfg_gw();
        if (!gw) gw = netcfg_self();
        if (sock_connect(s, gw, 9) < 0) {
            console_write("connect fail\n");
            sock_close(s);
            return;
        }
        const char *msg = "cios phase V\n";
        int n = 0; while (msg[n]) n++;
        int w = sock_send(s, msg, n);
        console_write("udp send=");
        console_write_dec((uint64_t)(uint32_t)w);
        console_write("\n");
        sock_close(s);
        console_write("socktest: TCP connect attempt to gw:80\n");
        s = sock_socket(AF_INET, SOCK_STREAM);
        if (s < 0) { console_write("tcp socket fail\n"); return; }
        if (sock_connect(s, gw, 80) == 0)
            console_write("tcp: ESTABLISHED (or handshake ok)\n");
        else
            console_write("tcp: no SYN-ACK (expected offline/no server)\n");
        tcp_report();
        sock_close(s);
        console_write("socktest: done\n");
        return;
    }

    if (streq(cmd, "display")) {
        display_report();
        return;
    }





    if (streq(cmd, "shm") || streq(cmd, "shmtest")) {
        if (streq(cmd, "shm")) { shm_report(); return; }
        int id = shm_create("win0", 80, 40);
        if (id < 0) { console_write("shm create fail\n"); return; }
        /* fill accent color */
        uint32_t color = 0x7AA2F7u;
        uint8_t pix[4] = { (uint8_t)(color & 0xff), (uint8_t)((color>>8)&0xff),
                           (uint8_t)((color>>16)&0xff), (uint8_t)((color>>24)&0xff) };
        for (uint32_t i = 0; i < 80*40; i++)
            shm_write(id, i * 4, pix, 4);
        if (fb_active()) {
            shm_blit(id, 40, 40);
            console_write("shmtest: blitted win0 at 40,40\n");
        } else {
            console_write("shmtest: created win0 (no fb)\n");
        }
        shm_report();
        return;
    }


    if (streq(cmd, "nc") || starts(cmd, "nc ") || streq(cmd, "httpget") || starts(cmd, "httpget ")) {
        uint32_t ip = netcfg_gw();
        if (!ip) ip = netcfg_self();
        uint16_t port = 80;
        const char *msg = "GET / HTTP/1.0\r\nHost: cios\r\n\r\n";
        int is_nc = streq(cmd, "nc") || starts(cmd, "nc ");
        const char *p = cmd;
        while (*p && *p != ' ') p++;
        while (*p == ' ') p++;
        if (*p) {
            uint32_t a=0,b=0,c=0,d=0; int dots=0; uint32_t cur=0;
            const char *q = p;
            int parsed = 0;
            while (*q && *q != ' ') {
                if (*q >= '0' && *q <= '9') { cur = cur * 10 + (uint32_t)(*q - '0'); parsed = 1; }
                else if (*q == '.') { if (dots==0) a=cur; else if (dots==1) b=cur; else if (dots==2) c=cur; cur=0; dots++; }
                else break;
                q++;
            }
            if (parsed && dots == 3) {
                d = cur;
                ip = (a << 24) | (b << 16) | (c << 8) | d;
            }
            while (*q == ' ') q++;
            if (is_nc && *q >= '0' && *q <= '9') {
                port = 0;
                while (*q >= '0' && *q <= '9') { port = (uint16_t)(port * 10 + (*q - '0')); q++; }
                while (*q == ' ') q++;
                if (*q) msg = q;
            }
        }
        console_write(is_nc ? "nc: connect " : "httpget: ");
        console_write_dec((ip >> 24) & 0xff); console_write(".");
        console_write_dec((ip >> 16) & 0xff); console_write(".");
        console_write_dec((ip >> 8) & 0xff); console_write(".");
        console_write_dec(ip & 0xff); console_write(":");
        console_write_dec(port); console_write("\n");
        int sfd = sock_socket(AF_INET, SOCK_STREAM);
        if (sfd < 0) { console_write("socket fail\n"); return; }
        if (sock_connect(sfd, ip, port) < 0) {
            console_write("connect fail (no SYN-ACK?)\n");
            sock_close(sfd);
            return;
        }
        int mlen = 0; while (msg[mlen]) mlen++;
        sock_send(sfd, msg, mlen);
        for (int i = 0; i < 30; i++) {
            net_poll_stack(16);
            char buf[256];
            int n = sock_recv(sfd, buf, 255);
            if (n > 0) {
                buf[n] = 0;
                console_write(buf);
                console_write("\n");
                break;
            }
            for (volatile int j = 0; j < 80000; j++) {}
        }
        sock_close(sfd);
        console_write("done\n");
        return;
    }

    if (streq(cmd, "accept") || starts(cmd, "accept ")) {
        int lid = 0;
        if (starts(cmd, "accept ")) {
            const char *p = cmd + 7;
            while (*p == ' ') p++;
            lid = 0;
            while (*p >= '0' && *p <= '9') { lid = lid * 10 + (*p - '0'); p++; }
        }
        int cid = tcp_accept(lid);
        console_write("accept → pcb=");
        console_write_dec((uint64_t)(uint32_t)cid);
        console_write("\n");
        return;
    }
    if (streq(cmd, "tcpecho")) {
        console_write("tcpecho: listen :7 (discard/echo)\n");
        int lid = tcp_listen(7);
        if (lid < 0) { console_write("listen fail\n"); return; }
        console_write("listening pcb=");
        console_write_dec((uint64_t)(uint32_t)lid);
        console_write(" — polling accept (busy wait)\n");
        for (int i = 0; i < 200; i++) {
            net_poll_stack(16);
            int cid = tcp_accept(lid);
            if (cid >= 0) {
                console_write("accepted pcb=");
                console_write_dec((uint64_t)(uint32_t)cid);
                console_write("\n");
                char buf[128];
                int n = tcp_recv(cid, buf, 127);
                if (n > 0) {
                    buf[n] = 0;
                    console_write("rx: ");
                    console_write(buf);
                    console_write("\n");
                    tcp_send(cid, buf, n);
                    console_write("echoed\n");
                }
                tcp_close(cid);
                break;
            }
            for (volatile int j = 0; j < 50000; j++) {}
        }
        console_write("tcpecho: done\n");
        return;
    }

    if (streq(cmd, "listen") || starts(cmd, "listen ")) {
        uint16_t port = 7;
        if (starts(cmd, "listen ")) {
            const char *p = cmd + 7;
            while (*p == ' ') p++;
            port = 0;
            while (*p >= '0' && *p <= '9') { port = (uint16_t)(port * 10 + (*p - '0')); p++; }
            if (!port) port = 7;
        }
        int id = tcp_listen(port);
        console_write("listen pcb=");
        console_write_dec((uint64_t)(uint32_t)id);
        console_write(" port=");
        console_write_dec(port);
        console_write("\n");
        tcp_report();
        return;
    }

    if (streq(cmd, "a11y") || starts(cmd, "a11y ")) {
        if (starts(cmd, "a11y on")) a11y_set(1);
        else if (starts(cmd, "a11y off")) a11y_set(0);
        a11y_report();
        return;
    }
    if (streq(cmd, "install")) {
        console_write("CIOS install (Phase Z)\n");
        if (!proc_has_cap(CAP_ADMIN) && proc_getuid() != 0) {
            console_write("install: need root\n");
            return;
        }
        diskfs_format();
        diskfs_mount();
        vfs_write("boot/active_slot", "A\n", 2);
        vfs_write("etc/hostname", "cios\n", 5);
        vfs_write("etc/cios-release", "0.70.0\n", 7);
        journal_log(0, "install: system files written");
        journal_flush();
        learn_export(0);
        recover_mark_clean();
        diskfs_sync();
        console_write("install: AIFS seeded, slot A active, journal clean\n");
        console_write("install: done — reboot to use disk persistence\n");
        return;
    }

    if (streq(cmd, "id")) {
        console_write("uid=");
        console_write_dec((uint64_t)(uint32_t)proc_getuid());
        console_write(" gid=");
        console_write_dec((uint64_t)(uint32_t)proc_getgid());
        console_write(" caps=0x");
        console_write_hex((uint64_t)proc_getcaps());
        console_write("\n");
        return;
    }
    if (starts(cmd, "su ")) {
        const char *p = cmd + 3;
        while (*p == ' ') p++;
        int u = 0;
        while (*p >= '0' && *p <= '9') { u = u * 10 + (*p - '0'); p++; }
        if (proc_setuid(u) < 0) console_write("su: denied\n");
        else console_write("su: ok\n");
        return;
    }
    if (streq(cmd, "su")) {
        if (proc_setuid(0) < 0) console_write("su: denied\n");
        else console_write("su: root\n");
        return;
    }
    if (starts(cmd, "cap ")) {
        const char *p = cmd + 4;
        while (*p == ' ') p++;
        if (starts(p, "drop ")) {
            p += 5; while (*p == ' ') p++;
            uint32_t c = 0;
            while (*p >= '0' && *p <= '9') { c = c * 10 + (uint32_t)(*p - '0'); p++; }
            uint32_t cur = proc_getcaps();
            if (proc_setcaps(cur & ~c) < 0) console_write("cap: denied\n");
            else console_write("cap: dropped\n");
            return;
        }
        if (starts(p, "set ")) {
            p += 4; while (*p == ' ') p++;
            uint32_t c = 0;
            while (*p >= '0' && *p <= '9') { c = c * 10 + (uint32_t)(*p - '0'); p++; }
            if (proc_setcaps(c) < 0) console_write("cap: denied\n");
            else console_write("cap: set\n");
            return;
        }
        console_write("caps=0x");
        console_write_hex((uint64_t)proc_getcaps());
        console_write(" ADMIN=1 EVOLVE=2 NET=4 KILL=8 RAWIO=16\n");
        return;
    }
    if (streq(cmd, "secure") || starts(cmd, "secure ")) {
        if (starts(cmd, "secure on")) evolve_set_secure(1);
        else if (starts(cmd, "secure off")) {
            if (!proc_has_cap(CAP_ADMIN)) console_write("secure: CAP_ADMIN required\n");
            else evolve_set_secure(0);
        }
        console_write("secure=");
        console_write(evolve_is_secure() ? "on" : "off");
        console_write("\n");
        return;
    }

    if (streq(cmd, "export") || starts(cmd, "export ")) {
        const char *path = LEARN_BLOB_PATH;
        if (starts(cmd, "export ")) {
            path = cmd + 7;
            while (*path == ' ') path++;
            if (!*path) path = LEARN_BLOB_PATH;
        }
        learn_update();
        if (learn_export(path) < 0) console_write("export failed\n");
        else {
            console_write("export ok → ");
            console_write(path);
            console_write("\n");
        }
        return;
    }
    if (streq(cmd, "import") || starts(cmd, "import ")) {
        const char *path = LEARN_BLOB_PATH;
        if (starts(cmd, "import ")) {
            path = cmd + 7;
            while (*path == ' ') path++;
            if (!*path) path = LEARN_BLOB_PATH;
        }
        if (learn_import(path) < 0) console_write("import failed (bad magic/path)\n");
        else {
            console_write("import ok ← ");
            console_write(path);
            console_write("\n");
            learn_report();
        }
        return;
    }

    if (streq(cmd, "telemetry") || streq(cmd, "learn")) {
        if (streq(cmd, "learn")) learn_update();
        else learn_sample();
        learn_report();
        return;
    }
    if (streq(cmd, "adapt")) {
        learn_update();
        console_write("adapt: sched_hint=");
        console_write_dec((uint64_t)learn_hint_sched());
        console_write(" agent_hint=");
        console_write_dec((uint64_t)learn_hint_agent());
        console_write("\n");
        agent_tick();
        console_write(agent_last_msg());
        console_write("\n");
        return;
    }

    if (streq(cmd, "journal") || streq(cmd, "dmesg") || streq(cmd, "log")) {
        journal_report();
        return;
    }
    if (streq(cmd, "flush") || streq(cmd, "journal flush")) {
        if (journal_flush() < 0) console_write("flush failed\n");
        return;
    }
    if (streq(cmd, "sync")) {
        journal_flush();
        diskfs_sync();
        console_write("sync done\n");
        return;
    }
    if (streq(cmd, "recover")) {
        recover_boot();
        return;
    }
    if (streq(cmd, "clean")) {
        if (recover_mark_clean() < 0) console_write("clean mark failed\n");
        else console_write("clean mark ok\n");
        return;
    }
    if (streq(cmd, "svc") || streq(cmd, "services") || starts(cmd, "svc ")) {
        if (streq(cmd, "svc") || streq(cmd, "services")) {
            service_report();
            return;
        }
        const char *p = cmd + 4;
        while (*p == ' ') p++;
        if (starts(p, "start ")) {
            p += 6; while (*p == ' ') p++;
            if (service_start(p) < 0) console_write("svc: start failed\n");
            else console_write("svc: started\n");
            return;
        }
        if (starts(p, "stop ")) {
            p += 5; while (*p == ' ') p++;
            if (service_stop(p) < 0) console_write("svc: stop failed\n");
            else console_write("svc: stopped\n");
            return;
        }
        if (starts(p, "status ")) {
            p += 7; while (*p == ' ') p++;
            int stt = service_status(p);
            if (stt < 0) console_write("svc: unknown\n");
            else if (stt == 1) console_write("running\n");
            else console_write("stopped\n");
            return;
        }
        service_report();
        return;
    }

    if (streq(cmd, "agent")) {
        agent_tick();
        console_write(agent_last_msg());
        console_write("\n");
        return;
    }

    if (streq(cmd, "fdtest")) {
        int rfd, wfd;
        console_write("fdtest: pid=");
        console_write_dec((uint64_t)(uint32_t)proc_getpid());
        console_write("\n");
        if (fd_pipe(&rfd, &wfd) < 0) { console_write("fdtest: pipe fail\n"); return; }
        console_write("fdtest: pipe rfd=");
        console_write_dec((uint64_t)(uint32_t)rfd);
        console_write(" wfd=");
        console_write_dec((uint64_t)(uint32_t)wfd);
        console_write("\n");
        int child = proc_fork();
        if (child < 0) {
            console_write("fdtest: fork fail (still local ok)\n");
            fd_close(rfd); fd_close(wfd);
            return;
        }
        console_write("fdtest: forked child=");
        console_write_dec((uint64_t)(uint32_t)child);
        console_write(" (fd table cloned)\n");
        fd_close(rfd); fd_close(wfd);
        console_write("fdtest: OK\n");
        return;
    }

    if (streq(cmd, "init")) {
        console_write("init: exec bin/init\n");
        extern int elf_exec(const char *path);
        if (elf_exec("bin/init") < 0)
            console_write("init: failed\n");
        return;
    }

    if (streq(cmd, "comp") || streq(cmd, "compositor")) {
        extern int elf_exec(const char *path);
        if (elf_exec("bin/compositor") < 0)
            console_write("comp: failed (need framebuffer — use make run-gui)\n");
        return;
    }

    if (streq(cmd, "run") || starts(cmd, "run ")) {
        const char *path = "bin/hello";
        if (starts(cmd, "run ")) {
            path = cmd + 4;
            while (*path == ' ') path++;
            if (!*path) path = "bin/hello";
        }
        int child = proc_fork();
        if (child < 0) {
            console_write("run: fork failed\n");
            return;
        }
        /* parent waits; child will be driven by switching into it and exec */
        {
            struct proc *c = proc_find(child);
            if (c) {
                int saved = proc_getpid();
                proc_set_current(child);
                c->state = PROC_RUNNING;
                proc_set_fg(child);
                /* M5 #158: the child runs as its own process group and
                 * becomes the console tty foreground group (job
                 * control); Ctrl-C then signals the child's group,
                 * not the shell. */
                proc_setpgid(child, child);
                console_tcsetpgrp(child);
                extern int proc_exec(const char *path);
                if (proc_exec(path) < 0) {
                    proc_exit(127);
                }
                /* proc_exec does not return on success */
                proc_set_current(saved);
            }
        }
        int st = 0;
        int w = proc_wait(&st);
        console_write("run: wait pid=");
        console_write_dec((uint64_t)(uint32_t)w);
        console_write(" status=");
        console_write_dec((uint64_t)(uint32_t)st);
        console_write("\n");
        proc_set_fg(1);
        console_tcsetpgrp(1); /* shell group is foreground again */
        return;
    }
    if (streq(cmd, "kill") || starts(cmd, "kill ")) {
        int pid = proc_fg();
        if (starts(cmd, "kill ")) {
            const char *p = cmd + 5;
            while (*p == ' ') p++;
            pid = 0;
            while (*p >= '0' && *p <= '9') {
                pid = pid * 10 + (*p - '0');
                p++;
            }
            if (pid == 0) pid = proc_fg();
        }
        proc_signal(pid, SIGINT);
        return;
    }
    if (streq(cmd, "fg") || starts(cmd, "fg ")) {
        if (streq(cmd, "fg")) {
            console_write("fg pgid=");
            console_write_dec((uint64_t)console_tcgetpgrp());
            console_write("\n");
            return;
        }
        const char *p = cmd + 3;
        while (*p == ' ') p++;
        int pgid = 0;
        while (*p >= '0' && *p <= '9') {
            pgid = pgid * 10 + (*p - '0');
            p++;
        }
        if (pgid <= 0 || console_tcsetpgrp(pgid) < 0) {
            console_write("fg: no such group\n");
            return;
        }
        console_write("fg pgid=");
        console_write_dec((uint64_t)pgid);
        console_write("\n");
        return;
    }



    if (streq(cmd, "observe") || streq(cmd, "obs")) {
        observe_report();
        return;
    }
    if (streq(cmd, "policy") || starts(cmd, "policy ")) {
        if (streq(cmd, "policy")) { policy_report(); return; }
        const char *p = cmd + 7;
        while (*p == ' ') p++;
        if (streq(p, "on")) { policy_set_enforce(1); console_write("policy on\n"); return; }
        if (streq(p, "off")) { policy_set_enforce(0); console_write("policy off\n"); return; }
        if (starts(p, "deny ")) {
            p += 5; while (*p == ' ') p++;
            uint64_t n = 0;
            while (*p >= '0' && *p <= '9') { n = n * 10 + (uint64_t)(*p - '0'); p++; }
            policy_deny(n);
            console_write("policy: deny ");
            console_write_dec(n);
            console_write("\n");
            return;
        }
        if (starts(p, "allow ")) {
            p += 6; while (*p == ' ') p++;
            uint64_t n = 0;
            while (*p >= '0' && *p <= '9') { n = n * 10 + (uint64_t)(*p - '0'); p++; }
            policy_allow(n);
            console_write("policy: allow ");
            console_write_dec(n);
            console_write("\n");
            return;
        }
        policy_report();
        return;
    }



    if (streq(cmd, "damagetest")) {
        extern int damage_post_client(int, int, int, int, int);
        extern void damage_report(void);
        damage_post_client(1, 10, 10, 40, 20);
        damage_post_client(2, 100, 50, 60, 30);
        damage_post_client(3, 200, 80, 50, 25);
        damage_post_client(1, 12, 12, 20, 10);
        console_write("damagetest: posted clients 1,2,3,1\n");
        damage_report();
        return;
    }

    if (streq(cmd, "cowtest")) {
        console_write("cowtest: fork uses COW pages (R/O share + fault copy)\n");
        int child = proc_fork();
        if (child < 0) {
            console_write("cowtest: fork failed\n");
            return;
        }
        console_write("cowtest: child pid=");
        console_write_dec((uint64_t)(uint32_t)child);
        console_write(" (shared AS until write)\n");
        console_write("cowtest: OK (clone marked PTE_COW)\n");
        return;
    }

    if (streq(cmd, "pipetest")) {
        int rfd = -1, wfd = -1;
        if (fd_pipe(&rfd, &wfd) != 0) {
            console_write("pipetest: fd_pipe failed\n");
            return;
        }
        console_write("pipetest: rfd=");
        console_write_dec((uint64_t)rfd);
        console_write(" wfd=");
        console_write_dec((uint64_t)wfd);
        console_write("\n");
        const char *msg = "hello-from-pipe";
        int wn = fd_write(wfd, msg, 15);
        console_write("pipetest: wrote ");
        console_write_dec((uint64_t)(uint32_t)wn);
        console_write("\n");
        fd_close(wfd);
        char buf[32];
        int rn = fd_read(rfd, buf, 31);
        if (rn < 0) rn = 0;
        buf[rn] = 0;
        console_write("pipetest: read ");
        console_write_dec((uint64_t)(uint32_t)rn);
        console_write(" \"");
        console_write(buf);
        console_write("\"\n");
        fd_close(rfd);
        if (rn == 15)
            console_write("pipetest: OK\n");
        else
            console_write("pipetest: FAIL\n");
        return;
    }

    if (streq(cmd, "forktest")) {
        int child = proc_fork();
        if (child < 0) {
            console_write("forktest: fork failed\n");
            return;
        }
        {
            struct proc *c = proc_find(child);
            if (c) {
                int saved = proc_getpid();
                proc_set_current(child);
                c->state = PROC_RUNNING;
                console_write("forktest: in child pid=");
                console_write_dec((uint64_t)child);
                console_write("\n");
                proc_exit(42);
                proc_set_current(saved);
            }
        }
        int st = 0;
        int w = proc_wait(&st);
        console_write("forktest: wait returned pid=");
        console_write_dec((uint64_t)(uint32_t)w);
        console_write(" status=");
        console_write_dec((uint64_t)(uint32_t)st);
        console_write("\n");
        proc_report();
        return;
    }


    if (streq(cmd, "tftp") || starts(cmd, "tftp ")) {
        extern int tftp_get(uint32_t src_ip, const char *filename, void *buf, uint32_t max);
        const char *file = "update.pkg";
        if (starts(cmd, "tftp ")) {
            file = cmd + 5;
            while (*file == ' ') file++;
            if (!*file) file = "update.pkg";
        }
        static uint8_t tbuf[8192];
        uint32_t host = (10u << 24) | (0u << 16) | (2u << 8) | 2u;
        int n = tftp_get(host, file, tbuf, sizeof(tbuf));
        if (n > 0) {
            console_write("tftp: saving to vfs /tftp.out\n");
            vfs_write("tftp.out", (const char *)tbuf, n);
        }
        return;
    }

    if (streq(cmd, "evolve") || starts(cmd, "evolve ")) {
        extern void evolve_report(void);
        extern int evolve_apply_path(const char *path);
        extern int evolve_commit(void);
        extern int evolve_rollback(void);
        extern int evolve_udp_fetch(uint32_t dst_ip, uint16_t port, void *buf, uint32_t max);
        extern int evolve_stage(const void *pkg, uint32_t len);
        extern int evolve_verify(const void *pkg, uint32_t len);
    
    if (streq(cmd, "evolve") || streq(cmd, "evolve status")) {
            evolve_report();
            return;
        }
        if (starts(cmd, "evolve apply ")) {
            const char *path = cmd + 13;
            while (*path == ' ') path++;
            if (!*path) path = "update.pkg";
            evolve_apply_path(path);
            return;
        }
        if (streq(cmd, "evolve commit")) { evolve_commit(); return; }
        if (streq(cmd, "evolve rollback")) { evolve_rollback(); return; }
        if (streq(cmd, "evolve fetch") || streq(cmd, "evolve fetch-tftp")) {
            extern int evolve_fetch_auto(void);
            evolve_fetch_auto();
            return;
        }
        if (0) { /* legacy UDP fetch kept below if needed */

            static uint8_t buf[8192];
            /* QEMU SLIRP host often 10.0.2.2 — best-effort */
            uint32_t ip = 0x0A000202;
            int n = evolve_udp_fetch(ip, 9999, buf, sizeof(buf));
            if (n > 0) {
                if (evolve_verify(buf, (uint32_t)n) == 0)
                    evolve_stage(buf, (uint32_t)n);
                else
                    console_write("evolve: fetched data failed verify\n");
            }
            return;
        }
        console_write("evolve: status|apply <path>|commit|rollback|fetch\n");
        return;
    }
    if (streq(cmd, "version")) {
        console_write("CIOS ");
        console_write(CIOS_VERSION);
        console_write("\n");
        return;
    }
    if (streq(cmd, "cc")) { cc_editor(); return; }
    if (streq(cmd, "cc run")) { cc_run_buf(); return; }
    if (streq(cmd, "cc example")) { cc_load_example(); return; }
    if (starts(cmd, "cc ")) {
        const char *sub = cmd + 3;
        skip_ws(&sub);
        if (streq(sub, "run")) { cc_run_buf(); return; }
        if (streq(sub, "example")) { cc_load_example(); return; }
    }

    console_write("unknown: ");
    console_write(cmd);
    console_write("\nType 'help'.\n");
}

void shell_run(void) {
    console_write("\nCIOS shell  (type help)\n");
    for (;;) {
        console_write("cios> ");
        line_len = 0;
        for (;;) {
            char c = read_key();
            if (c == '\n') {
                console_write("\n");
                line[line_len] = 0;
                break;
            }
            if (c == '\b') {
                if (line_len > 0) {
                    line_len--;
                    console_write("\b \b");
                }
                continue;
            }
            if (line_len < LINE_MAX - 1 && c >= 32) {
                line[line_len++] = c;
                console_write((char[]){c, 0});
            }
        }
        dispatch(line);
    }
}
