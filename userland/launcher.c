/* launcher.c — CIOS userspace shell, phase 1.
 *
 * Owns the app registry (apps/manifest), app lifecycle (fork/exec,
 * kill/reap), and the window table (shell/windows). The compositor
 * renders the desktop, taskbar and launcher grid and routes user
 * input; it asks the launcher to launch or close apps by writing
 * shell/request. This program never draws to the framebuffer.
 *
 * IPC (VFS text files, polled by both sides):
 *   apps/manifest - registry, set by the kernel at boot (vfs.c).
 *   shell/windows - written by the launcher on every window-table
 *     change: a "last_req=<seq>" line plus one
 *     "title|shm|x|y|w|h|pid" line per window.
 *   shell/request - written by the compositor: a "seq=<n>" line plus
 *     one command line ("launch <name>" or "close <pid>"). The
 *     launcher processes a request only when seq > last_req, then
 *     writes shell/windows (which carries last_req) so the
 *     compositor knows the request was consumed.
 *
 * set-title (phase 1): the title comes from the manifest at
 * registration; runtime title changes by apps are v2.
 * close (phase 1): SIGINT terminates the app (no graceful shutdown
 * handshake; v2). The launcher reaps the child and removes the
 * window, so the compositor stops blitting it.
 *
 * One instance per app by default: launching an app that is already
 * running is a no-op (the compositor focuses the existing window).
 *
 * Freestanding: _start, int $0x80 syscalls, static buffers only.
 * No malloc, no stdio, no libc.
 */

typedef unsigned long ulong;
typedef unsigned int uint32_t;
typedef unsigned char uint8_t;
typedef long int64_t;

#define SYS_EXIT 0
#define SYS_WRITE 1
#define SYS_GETTICKS 3
#define SYS_OPEN 6
#define SYS_READ 7
#define SYS_CLOSE 8
#define SYS_FORK 13
#define SYS_WAIT 14
#define SYS_EXEC 16
#define SYS_KILL 17
#define SYS_SLEEP 21
#define SYS_WRITE_PATH 48

#define SIGINT 2

static long sc3(long n, long a0, long a1, long a2) {
    long ret;
    __asm__ volatile (
        "mov %1, %%rax\nmov %2, %%rdi\nmov %3, %%rsi\nmov %4, %%rdx\nint $0x80\nmov %%rax, %0\n"
        : "=r"(ret) : "r"(n), "r"(a0), "r"(a1), "r"(a2)
        : "rax","rdi","rsi","rdx","memory");
    return ret;
}
static void exit(int c) { sc3(SYS_EXIT, c, 0, 0); for (;;) { } }
static long write(int fd, const char *s, long n) { return sc3(SYS_WRITE, fd, (long)s, n); }
static long getticks(void) { return sc3(SYS_GETTICKS, 0, 0, 0); }
/* Yield-based wait: SYS_SLEEP (timer_sleep_until) blocks the WRONG
 * thread (the global `current` is unreliable at sleep entry), so
 * never call it. Yield until the target tick instead; the scheduler
 * alternates correctly on yield. */
static void wait_ticks(long t) {
    long target = getticks() + t;
    while (getticks() < target) sc3(2, 0, 0, 0); /* SYS_YIELD */
}
static long open(const char *path) { return sc3(SYS_OPEN, (long)path, 0, 0); }
static long read(int fd, char *buf, long n) { return sc3(SYS_READ, fd, (long)buf, n); }
static long close(int fd) { return sc3(SYS_CLOSE, fd, 0, 0); }
static int fork(void) { return (int)sc3(SYS_FORK, 0, 0, 0); }
static int wait(int *st) { return (int)sc3(SYS_WAIT, (long)st, 0, 0); }
static long exec(const char *path) { return sc3(SYS_EXEC, (long)path, 0, 0); }
static int kill(int pid, int sig) { return (int)sc3(SYS_KILL, pid, sig, 0); }
static long write_path(const char *path, const char *buf, long len) {
    return sc3(SYS_WRITE_PATH, (long)path, (long)buf, len);
}

#define MAX_APPS 12
#define MAX_WINS 8
#define MANIFEST_PATH "apps/manifest"
#define WINDOWS_PATH "shell/windows"
#define REQUEST_PATH "shell/request"

struct App {
    char name[24];
    char path[32];
    char cat[16];
    char icon;
    int w, h;
    char shm[16];   /* "" = no SHM region (fullscreen app, not windowed) */
    int avail;      /* binary present in VFS */
};

struct Win {
    int app;        /* index into apps[] */
    int pid;
    char title[24];
    char shm[16];
    int x, y, w, h;
};

static struct App apps[MAX_APPS];
static int n_apps = 0;
static struct Win wins[MAX_WINS];
static int n_wins = 0;
static int last_req = 0;
static int cascade = 0;

/* Spawn intent for fork+exec (see compositor.c): this kernel's fork
 * restarts the child at _start instead of resuming it after the
 * syscall, so the child inherits these globals via the cloned
 * address space and execs the path at _start. */
static int spawn_flag = 0;
static char spawn_path[32];

static char io_buf[2048];
static char out_buf[2048];

/* --- tiny string helpers (no libc) --- */

static int streq(const char *a, const char *b) {
    int i = 0;
    while (a[i] && b[i] && a[i] == b[i]) i++;
    return a[i] == b[i];
}

static int starts_with(const char *s, const char *pre) {
    int i = 0;
    while (pre[i]) {
        if (s[i] != pre[i]) return 0;
        i++;
    }
    return 1;
}

static void scpy(char *d, const char *s, int max) {
    int i = 0;
    while (i < max - 1 && s[i]) { d[i] = s[i]; i++; }
    d[i] = 0;
}

static int parse_int(const char *s) {
    int v = 0, neg = 0;
    if (*s == '-') { neg = 1; s++; }
    while (*s >= '0' && *s <= '9') { v = v * 10 + (*s - '0'); s++; }
    return neg ? -v : v;
}

/* Append s to d (max bytes incl. NUL). Returns chars written. */
static int append(char *d, int max, const char *s) {
    int i = 0;
    while (i < max - 1 && s[i]) { d[i] = s[i]; i++; }
    d[i] = 0;
    return i;
}

/* Append a decimal integer to d. Returns chars written. */
static int append_int(char *d, int max, int v) {
    char tmp[16];
    int i = 0, neg = 0, n = 0;
    if (v < 0) { neg = 1; v = -v; }
    if (v == 0) tmp[i++] = '0';
    while (v) { tmp[i++] = (char)('0' + (v % 10)); v /= 10; }
    if (neg) tmp[i++] = '-';
    while (i > 0 && n < max - 1) d[n++] = tmp[--i];
    d[n] = 0;
    return n;
}

/* Copy field idx (0-based, split on '|') of a line into out. Returns 1 if present. */
static int field(const char *line, int linelen, int idx, char *out, int max) {
    int f = 0, i = 0, o = 0;
    while (i < linelen && f < idx) {
        if (line[i] == '|') f++;
        i++;
    }
    if (f != idx) return 0;
    while (i < linelen && line[i] != '|' && o < max - 1) out[o++] = line[i++];
    out[o] = 0;
    return 1;
}

/* --- manifest --- */

static void parse_manifest(const char *buf, int len) {
    int pos = 0;
    while (pos < len) {
        int eol = pos;
        while (eol < len && buf[eol] != '\n') eol++;
        int ll = eol - pos;
        if (ll > 0 && buf[pos] != '#') {
            char f_name[24], f_path[32], f_cat[16], f_icon[4], f_w[8], f_h[8], f_shm[16];
            if (field(buf + pos, ll, 0, f_name, sizeof(f_name)) &&
                field(buf + pos, ll, 1, f_path, sizeof(f_path)) &&
                field(buf + pos, ll, 2, f_cat, sizeof(f_cat)) &&
                field(buf + pos, ll, 3, f_icon, sizeof(f_icon)) &&
                field(buf + pos, ll, 4, f_w, sizeof(f_w)) &&
                field(buf + pos, ll, 5, f_h, sizeof(f_h)) &&
                field(buf + pos, ll, 6, f_shm, sizeof(f_shm))) {
                if (n_apps < MAX_APPS) {
                    int a = n_apps++;
                    scpy(apps[a].name, f_name, 24);
                    scpy(apps[a].path, f_path, 32);
                    scpy(apps[a].cat, f_cat, 16);
                    apps[a].icon = f_icon[0];
                    apps[a].w = parse_int(f_w);
                    apps[a].h = parse_int(f_h);
                    if (f_shm[0] == '-' && f_shm[1] == 0) apps[a].shm[0] = 0;
                    else scpy(apps[a].shm, f_shm, 16);
                    apps[a].avail = 0;
                }
            }
        }
        pos = eol + 1;
    }
}

/* Built-in fallback (Hello only) if apps/manifest cannot be read. */
static void builtin_manifest(void) {
    n_apps = 1;
    scpy(apps[0].name, "Hello", 24);
    scpy(apps[0].path, "bin/guihello", 32);
    scpy(apps[0].cat, "Apps", 16);
    apps[0].icon = 'H';
    apps[0].w = 64;
    apps[0].h = 16;
    scpy(apps[0].shm, "win0", 16);
    apps[0].avail = 0;
}

/* --- window table --- */

static int find_app(const char *name) {
    for (int i = 0; i < n_apps; i++)
        if (streq(apps[i].name, name)) return i;
    return -1;
}

static int find_win_by_app(int ai) {
    for (int i = 0; i < n_wins; i++)
        if (wins[i].app == ai) return i;
    return -1;
}

static int find_win_by_pid(int pid) {
    for (int i = 0; i < n_wins; i++)
        if (wins[i].pid == pid) return i;
    return -1;
}

static void remove_win(int wi) {
    if (wi < 0 || wi >= n_wins) return;
    for (int i = wi; i < n_wins - 1; i++) wins[i] = wins[i + 1];
    n_wins--;
}

/* Returns 1 if a window was removed. */
static int remove_window_by_pid(int pid) {
    int wi = find_win_by_pid(pid);
    if (wi < 0) return 0;
    remove_win(wi);
    return 1;
}

static void write_windows(void) {
    int n = 0;
    n += append(out_buf + n, (int)sizeof(out_buf) - n, "# shell/windows\n");
    n += append(out_buf + n, (int)sizeof(out_buf) - n, "last_req=");
    n += append_int(out_buf + n, (int)sizeof(out_buf) - n, last_req);
    n += append(out_buf + n, (int)sizeof(out_buf) - n, "\n");
    for (int i = 0; i < n_wins; i++) {
        n += append(out_buf + n, (int)sizeof(out_buf) - n, wins[i].title);
        n += append(out_buf + n, (int)sizeof(out_buf) - n, "|");
        n += append(out_buf + n, (int)sizeof(out_buf) - n, wins[i].shm);
        n += append(out_buf + n, (int)sizeof(out_buf) - n, "|");
        n += append_int(out_buf + n, (int)sizeof(out_buf) - n, wins[i].x);
        n += append(out_buf + n, (int)sizeof(out_buf) - n, "|");
        n += append_int(out_buf + n, (int)sizeof(out_buf) - n, wins[i].y);
        n += append(out_buf + n, (int)sizeof(out_buf) - n, "|");
        n += append_int(out_buf + n, (int)sizeof(out_buf) - n, wins[i].w);
        n += append(out_buf + n, (int)sizeof(out_buf) - n, "|");
        n += append_int(out_buf + n, (int)sizeof(out_buf) - n, wins[i].h);
        n += append(out_buf + n, (int)sizeof(out_buf) - n, "|");
        n += append_int(out_buf + n, (int)sizeof(out_buf) - n, wins[i].pid);
        n += append(out_buf + n, (int)sizeof(out_buf) - n, "\n");
    }
    write_path(WINDOWS_PATH, out_buf, n);
}

/* --- requests --- */

/* Read shell/request. Returns 1 if it holds a valid seq + command. */
static int read_request(char *cmd, int cmdmax, int *seq_out) {
    int fd = (int)open(REQUEST_PATH);
    if (fd < 0) return 0;
    int n = (int)read(fd, io_buf, (long)sizeof(io_buf) - 1);
    close(fd);
    if (n <= 0) return 0;
    io_buf[n] = 0;
    int seq = -1;
    cmd[0] = 0;
    int pos = 0;
    while (pos < n) {
        int eol = pos;
        while (eol < n && io_buf[eol] != '\n') eol++;
        int ll = eol - pos;
        if (ll > 4 && starts_with(io_buf + pos, "seq=")) {
            seq = parse_int(io_buf + pos + 4);
        } else if (ll > 0 && io_buf[pos] != '#') {
            int c = 0;
            while (c < ll && c < cmdmax - 1) { cmd[c] = io_buf[pos + c]; c++; }
            cmd[c] = 0;
        }
        pos = eol + 1;
    }
    if (seq < 0 || cmd[0] == 0) return 0;
    *seq_out = seq;
    return 1;
}

static void launch_app(int ai) {
    if (n_wins >= MAX_WINS) return;
    spawn_flag = 1;
    scpy(spawn_path, apps[ai].path, 32);
    int pid = fork();
    if (pid < 0) { spawn_flag = 0; return; }
    if (pid == 0) {
        /* POSIX-style resume: exec directly. */
        exec(spawn_path);
        exit(1);
    }
    /* parent: do NOT clear spawn_flag here (same race as the
     * compositor: the child reads its own copy in _start; the parent
     * re-sets it before the next fork). */
    int wi = n_wins++;
    wins[wi].app = ai;
    wins[wi].pid = pid;
    scpy(wins[wi].title, apps[ai].name, 24);
    scpy(wins[wi].shm, apps[ai].shm, 16);
    wins[wi].w = apps[ai].w;
    wins[wi].h = apps[ai].h;
    wins[wi].x = 40 + cascade * 30;
    wins[wi].y = 60 + cascade * 30;
    if (wins[wi].x > 800) wins[wi].x = 40;
    if (wins[wi].y > 600) wins[wi].y = 60;
    cascade = (cascade + 1) % 8;
}

static void process_request(const char *cmd) {
    if (starts_with(cmd, "launch ")) {
        const char *name = cmd + 7;
        int ai = find_app(name);
        if (ai < 0) { write(1, "launcher: unknown app\n", 22); return; }
        if (!apps[ai].avail) { write(1, "launcher: app not installed\n", 28); return; }
        if (apps[ai].shm[0] == 0) { write(1, "launcher: app not windowed yet\n", 31); return; }
        if (find_win_by_app(ai) >= 0) return; /* already running: one instance */
        launch_app(ai);
    } else if (starts_with(cmd, "close ")) {
        int pid = parse_int(cmd + 6);
        int wi = find_win_by_pid(pid);
        if (wi < 0) return;
        kill(wins[wi].pid, SIGINT);
        remove_win(wi); /* compositor stops blitting it at once; zombie reaped below */
    }
}

void _start(void) {
    /* Fork-child entry: if our parent forked us to run a program,
     * exec it now, before any other initialisation. */
    if (spawn_flag) {
        spawn_flag = 0;
        exec(spawn_path);
        exit(1);
    }
    write(1, "launcher: starting\n", 19);
    int fd = (int)open(MANIFEST_PATH);
    if (fd >= 0) {
        int n = (int)read(fd, io_buf, (long)sizeof(io_buf) - 1);
        close(fd);
        if (n > 0) parse_manifest(io_buf, n);
    }
    if (n_apps == 0) builtin_manifest();
    for (int i = 0; i < n_apps; i++) {
        int f = (int)open(apps[i].path);
        apps[i].avail = (f >= 0);
        if (f >= 0) close(f);
    }
    /* Publish the initial (empty) window table so the compositor can
     * read last_req even before any window exists. */
    write_windows();
    write(1, "launcher: ready\n", 16);
    long last_reap = getticks();
    for (;;) {
        char cmd[64];
        int seq = 0;
        if (read_request(cmd, (int)sizeof(cmd), &seq) && seq > last_req) {
            process_request(cmd);
            last_req = seq;
            write_windows(); /* always: carries last_req, the request ack */
        }
        long now = getticks();
        if (now - last_reap > 50) {
            last_reap = now;
            int st = 0;
            int pid = wait(&st);
            if (pid > 0 && remove_window_by_pid(pid)) write_windows();
        }
        wait_ticks(2); /* ~20ms: responsive to clicks, no busy loop */
    }
}
