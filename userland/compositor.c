/* compositor.c — CIOS userspace compositor, phase 1.
 *
 * The display server. Claims the framebuffer, starts the launcher
 * (bin/launcher) as a child, renders the desktop, and routes input.
 *
 * Phase 1 replaces the old simulated clients (two hardcoded fake
 * windows + self-posted damage) with real client tracking: windows
 * come from real processes, listed by the launcher in shell/windows.
 * The compositor blits each window's SHM region into its frame and
 * draws the window chrome (title bar from the manifest title,
 * close button), the 32px bottom taskbar, and the launcher grid.
 *
 * Input routing (phase 1):
 *   keys 1-9  launch apps 0-8 (from apps/manifest)
 *   Tab       cycle focus
 *   ESC       close the focused window
 *   Q         quit the compositor (existing behaviour)
 *   mouse     click-to-focus, drag by title bar, close button,
 *             right-click title bar to close, CIOS button toggles
 *             the launcher grid, taskbar buttons focus windows.
 *
 * The compositor is the only process that draws (all FB syscalls
 * require the display owner). Apps draw into SHM regions; the
 * compositor blits them. Apps must NOT poll keyboard input: the
 * PS/2 scancode queue is shared, so an app polling input would
 * steal keys from the compositor. Input delivery to a focused
 * window is a later phase.
 *
 * IPC (VFS text files, polled by both sides) — see launcher.c:
 *   apps/manifest - registry, read at startup (built-in fallback).
 *   shell/windows - written by the launcher; read every tick.
 *     The compositor keeps its own window positions (drag is
 *     local); the file supplies new windows and removals, plus
 *     last_req (the launcher's ack for our requests).
 *   shell/request - written by the compositor. One outstanding
 *     request at a time: a new request is written only once the
 *     previous one was consumed (last_req >= last written seq);
 *     until then it is held in a pending slot.
 *
 * set-title (phase 1): the title comes from the manifest at
 * registration; runtime title changes by apps are v2.
 * close (phase 1): the compositor writes "close <pid>"; the
 * launcher SIGINTs the app and removes the window.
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
#define SYS_FB_INFO 9
#define SYS_FB_FILL 10
#define SYS_FB_TEXT 11
#define SYS_POLL_IN 12
#define SYS_FORK 13
#define SYS_WAIT 14
#define SYS_EXEC 16
#define SYS_MOUSE 18
#define SYS_DAMAGE_POLL 23
#define SYS_DISPLAY_CLAIM 25
#define SYS_DISPLAY_RELEASE 26
#define SYS_DISPLAY_QUERY 27
#define SYS_SHM_ATTACH 29
#define SYS_SHM_BLIT 31
#define SYS_POLL 37
#define SYS_EVENTFD_CREATE 42
#define SYS_WRITE_PATH 48

#define POLLIN 1
struct pollfd { int fd; short events; short revents; };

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
static long poll(struct pollfd *fds, int nfds, int timeout) {
    return sc3(SYS_POLL, (long)fds, nfds, timeout);
}
static long eventfd_create(void) { return sc3(SYS_EVENTFD_CREATE, 0, 0, 0); }
static long poll_input(void) { return sc3(SYS_POLL_IN, 0, 0, 0); }
static long damage_poll(void) { return sc3(SYS_DAMAGE_POLL, 0, 0, 0); }
static long display_claim(long mode) { return sc3(SYS_DISPLAY_CLAIM, mode, 0, 0); }
static long display_release(void) { return sc3(SYS_DISPLAY_RELEASE, 0, 0, 0); }
static long display_query(void) { return sc3(SYS_DISPLAY_QUERY, 0, 0, 0); }
static long shm_attach(const char *n) { return sc3(SYS_SHM_ATTACH, (long)n, 0, 0); }
static long shm_blit(int id, int x, int y) {
    return sc3(SYS_SHM_BLIT, id, ((long)(x & 0xFFFF) << 16) | (y & 0xFFFF), 0);
}
static long open(const char *path) { return sc3(SYS_OPEN, (long)path, 0, 0); }
static long read(int fd, char *buf, long n) { return sc3(SYS_READ, fd, (long)buf, n); }
static long close(int fd) { return sc3(SYS_CLOSE, fd, 0, 0); }
static int fork(void) { return (int)sc3(SYS_FORK, 0, 0, 0); }
static int wait(int *st) { return (int)sc3(SYS_WAIT, (long)st, 0, 0); }
static long exec(const char *path) { return sc3(SYS_EXEC, (long)path, 0, 0); }
static long write_path(const char *path, const char *buf, long len) {
    return sc3(SYS_WRITE_PATH, (long)path, (long)buf, len);
}

struct fb_user_info { uint32_t width, height, pitch, bpp, active; };
struct fb_mouse { int x, y, buttons, present; };
static long fb_info(struct fb_user_info *i) { return sc3(SYS_FB_INFO, (long)i, 0, 0); }
static long fb_fill(int x, int y, int w, int h, uint32_t c) {
    return sc3(SYS_FB_FILL, ((long)(x & 0xFFFF) << 16) | (y & 0xFFFF),
               ((long)(w & 0xFFFF) << 16) | (h & 0xFFFF), (long)c);
}
static long fb_text(int x, int y, const char *s, uint32_t fg) {
    return sc3(SYS_FB_TEXT, ((long)(x & 0xFFFF) << 16) | (y & 0xFFFF), (long)s, (long)fg);
}
static long mouse(struct fb_mouse *m) { return sc3(SYS_MOUSE, (long)m, 0, 0); }

/* Palette (unchanged from the old compositor). */
#define COL_BG 0x1A1B26
#define COL_PANEL 0x24283B
#define COL_ACCENT 0x7AA2F7
#define COL_TEXT 0xC0CAF5
#define COL_DIM 0x565F89
#define COL_GREEN 0x9ECE6A
#define COL_WARN 0xE0AF68
#define COL_RED 0xF7768E
#define COL_CURSOR 0xFFFFFF

#define TITLE_H 22
#define TASKBAR_H 32
#define TOPBAR_H 28
#define GRID_W 360
#define GRID_ROW_H 20
#define TB_BTN_X0 72
#define TB_BTN_W 96
#define TB_BTN_STEP 100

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
    int pid;
    char title[24];
    char shm[16];
    int x, y, w, h;
};

static struct App apps[MAX_APPS];
static int n_apps = 0;
static struct Win wins[MAX_WINS];
static int n_wins = 0;
static int focused = -1;
static int grid_open = 0;
static int launcher_pid = -1;

/* Request flow control (compositor -> launcher). */
static int req_seq = 1;
static int last_written_seq = 0;
static int last_req = 0; /* launcher ack, from shell/windows */
static int pending = 0;
static char pending_cmd[64];

/* Mouse state. */
static int prev_buttons = 0;
static int drag_win = -1;
static int drag_dx = 0, drag_dy = 0;

/* Spawn intent for fork+exec. This kernel's fork does NOT resume the
 * child after the syscall: the child restarts at _start (its address
 * space is a clone of the parent's, so it inherits these globals).
 * The parent sets spawn_flag + spawn_path before forking; the child
 * sees them at _start and execs the path immediately, before any
 * other initialisation. The lp == 0 branch in start_launcher covers
 * a POSIX-style fork (child resumes after the syscall) as well. */
static char io_buf[2048];
static char out_buf[2048];

/* --- tiny string helpers (no libc) --- */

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

static int append(char *d, int max, const char *s) {
    int i = 0;
    while (i < max - 1 && s[i]) { d[i] = s[i]; i++; }
    d[i] = 0;
    return i;
}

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

static void read_manifest(void) {
    int fd = (int)open(MANIFEST_PATH);
    if (fd < 0) { builtin_manifest(); return; }
    int n = (int)read(fd, io_buf, (long)sizeof(io_buf) - 1);
    close(fd);
    if (n <= 0) { builtin_manifest(); return; }
    parse_manifest(io_buf, n);
    if (n_apps == 0) builtin_manifest();
    for (int i = 0; i < n_apps; i++) {
        int f = (int)open(apps[i].path);
        apps[i].avail = (f >= 0);
        if (f >= 0) close(f);
    }
}

/* --- window table (synced from shell/windows) --- */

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

static void read_windows(void) {
    int fd = (int)open(WINDOWS_PATH);
    if (fd < 0) return;
    int n = (int)read(fd, io_buf, (long)sizeof(io_buf) - 1);
    close(fd);
    if (n <= 0) return;
    io_buf[n] = 0;
    int seen_pid[MAX_WINS];
    int n_seen = 0;
    int pos = 0;
    while (pos < n) {
        int eol = pos;
        while (eol < n && io_buf[eol] != '\n') eol++;
        int ll = eol - pos;
        if (ll > 9 && starts_with(io_buf + pos, "last_req=")) {
            last_req = parse_int(io_buf + pos + 9);
        } else if (ll > 0 && io_buf[pos] != '#') {
            char f_title[24], f_shm[16], f_x[8], f_y[8], f_w[8], f_h[8], f_pid[8];
            if (field(io_buf + pos, ll, 0, f_title, sizeof(f_title)) &&
                field(io_buf + pos, ll, 1, f_shm, sizeof(f_shm)) &&
                field(io_buf + pos, ll, 2, f_x, sizeof(f_x)) &&
                field(io_buf + pos, ll, 3, f_y, sizeof(f_y)) &&
                field(io_buf + pos, ll, 4, f_w, sizeof(f_w)) &&
                field(io_buf + pos, ll, 5, f_h, sizeof(f_h)) &&
                field(io_buf + pos, ll, 6, f_pid, sizeof(f_pid))) {
                int pid = parse_int(f_pid);
                if (n_seen < MAX_WINS) seen_pid[n_seen++] = pid;
                int wi = find_win_by_pid(pid);
                if (wi < 0 && n_wins < MAX_WINS) {
                    wi = n_wins++;
                    wins[wi].pid = pid;
                    scpy(wins[wi].title, f_title, 24);
                    scpy(wins[wi].shm, f_shm, 16);
                    wins[wi].x = parse_int(f_x);
                    wins[wi].y = parse_int(f_y);
                    wins[wi].w = parse_int(f_w);
                    wins[wi].h = parse_int(f_h);
                    if (focused < 0) focused = wi; /* new windows take focus */
                }
                /* Existing window: keep the local position (drag is
                 * ours); title/shm/size are fixed at registration. */
            }
        }
        pos = eol + 1;
    }
    for (int i = n_wins - 1; i >= 0; i--) {
        int found = 0;
        for (int j = 0; j < n_seen; j++)
            if (seen_pid[j] == wins[i].pid) { found = 1; break; }
        if (!found) {
            remove_win(i);
            if (focused == i) focused = -1;
            else if (focused > i) focused--;
        }
    }
    if (n_wins == 0) focused = -1;
    else if (focused < 0) focused = n_wins - 1;
    else if (focused >= n_wins) focused = n_wins - 1;
}

/* --- requests (compositor -> launcher) --- */

static void queue_launch(const char *name) {
    if (pending) return; /* one outstanding request at a time */
    pending = 1;
    int n = append(pending_cmd, (int)sizeof(pending_cmd), "launch ");
    append(pending_cmd + n, (int)sizeof(pending_cmd) - n, name);
}

static void queue_close(int pid) {
    if (pending) return;
    pending = 1;
    int n = append(pending_cmd, (int)sizeof(pending_cmd), "close ");
    append_int(pending_cmd + n, (int)sizeof(pending_cmd) - n, pid);
}

static void maybe_send_request(void) {
    if (!pending) return;
    if (last_written_seq != 0 && last_req < last_written_seq) return;
    int n = 0;
    n += append(out_buf + n, (int)sizeof(out_buf) - n, "seq=");
    n += append_int(out_buf + n, (int)sizeof(out_buf) - n, req_seq);
    n += append(out_buf + n, (int)sizeof(out_buf) - n, "\n");
    n += append(out_buf + n, (int)sizeof(out_buf) - n, pending_cmd);
    n += append(out_buf + n, (int)sizeof(out_buf) - n, "\n");
    write_path(REQUEST_PATH, out_buf, n);
    last_written_seq = req_seq;
    req_seq++;
    pending = 0;
}

/* --- drawing --- */

static void draw_cursor(int x, int y) {
    fb_fill(x, y, 12, 2, COL_CURSOR);
    fb_fill(x, y, 2, 12, COL_CURSOR);
}

static void draw_window(int i, int is_focused) {
    int x = wins[i].x, y = wins[i].y, w = wins[i].w, h = wins[i].h;
    uint32_t accent = is_focused ? COL_ACCENT : COL_DIM;
    fb_fill(x + 3, y + 3, w, h + TITLE_H, 0x0D0E13);
    fb_fill(x, y, w, h + TITLE_H, COL_PANEL);
    fb_fill(x, y, w, TITLE_H, accent);
    fb_text(x + 6, y + 5, wins[i].title, is_focused ? 0x1A1B26 : COL_TEXT);
    fb_fill(x + w - 16, y + 4, 10, 10, COL_RED);
    long id = shm_attach(wins[i].shm);
    if (id >= 0) {
        shm_blit((int)id, x, y + TITLE_H);
    } else {
        fb_text(x + 6, y + TITLE_H + 4, "starting...", COL_DIM);
    }
}

static void grid_geom(int hh, int *gx, int *gy, int *gw, int *gh) {
    *gw = GRID_W;
    *gh = 28 + n_apps * GRID_ROW_H + 8;
    *gx = 8;
    *gy = hh - TASKBAR_H - *gh - 8;
}

static void draw_grid(int ww, int hh) {
    int gx, gy, gw, gh;
    (void)ww;
    grid_geom(hh, &gx, &gy, &gw, &gh);
    fb_fill(gx, gy, gw, gh, COL_PANEL);
    fb_fill(gx, gy, gw, 28, COL_ACCENT);
    fb_text(gx + 8, gy + 8, "Applications", 0x1A1B26);
    for (int i = 0; i < n_apps; i++) {
        int ry = gy + 28 + i * GRID_ROW_H;
        char iconbuf[8];
        iconbuf[0] = '['; iconbuf[1] = apps[i].icon; iconbuf[2] = ']';
        iconbuf[3] = ' '; iconbuf[4] = 0;
        uint32_t fg = COL_TEXT;
        const char *suffix = "";
        if (!apps[i].avail) { fg = COL_DIM; suffix = " (soon)"; }
        else if (apps[i].shm[0] == 0) { fg = COL_DIM; suffix = " (fullscreen)"; }
        fb_text(gx + 8, ry + 4, iconbuf, fg);
        fb_text(gx + 44, ry + 4, apps[i].name, fg);
        fb_text(gx + 180, ry + 4, apps[i].cat, COL_DIM);
        if (suffix[0]) fb_text(gx + 260, ry + 4, suffix, COL_DIM);
    }
}

static void draw_taskbar(int ww, int hh) {
    int y0 = hh - TASKBAR_H;
    fb_fill(0, y0, ww, TASKBAR_H, COL_PANEL);
    fb_fill(4, y0 + 4, 64, TASKBAR_H - 8, grid_open ? COL_GREEN : COL_ACCENT);
    fb_text(12, y0 + 10, "CIOS", 0x1A1B26);
    for (int i = 0; i < n_wins; i++) {
        int bx = TB_BTN_X0 + i * TB_BTN_STEP;
        if (bx + TB_BTN_W > ww - 110) break;
        fb_fill(bx, y0 + 4, TB_BTN_W, TASKBAR_H - 8,
                (i == focused) ? COL_ACCENT : COL_DIM);
        fb_text(bx + 6, y0 + 10, wins[i].title,
                (i == focused) ? 0x1A1B26 : COL_TEXT);
    }
    {
        long t = getticks() / 100;
        char buf[24];
        int n = append(buf, (int)sizeof(buf), "t=");
        n += append_int(buf + n, (int)sizeof(buf) - n, (int)t);
        append(buf + n, (int)sizeof(buf) - n, "s");
        fb_text(ww - 100, y0 + 10, buf, COL_DIM);
    }
}

static void draw_desktop(int ww, int hh, int mx, int my) {
    fb_fill(0, 0, ww, hh, COL_BG);
    fb_fill(0, 0, ww, TOPBAR_H, COL_PANEL);
    fb_text(12, 8, "CIOS 1.0 - userspace shell (phase 1)", COL_ACCENT);
    if (launcher_pid <= 0) fb_text(ww - 220, 8, "launcher not running", COL_WARN);
    for (int i = 0; i < n_wins; i++)
        if (i != focused) draw_window(i, 0);
    if (focused >= 0 && focused < n_wins) draw_window(focused, 1);
    if (grid_open) draw_grid(ww, hh);
    draw_taskbar(ww, hh);
    draw_cursor(mx, my);
}

/* --- input --- */

static int in_win(int i, int x, int y) {
    return x >= wins[i].x && x < wins[i].x + wins[i].w &&
           y >= wins[i].y && y < wins[i].y + wins[i].h + TITLE_H;
}

static int hit_window(int x, int y) {
    if (focused >= 0 && focused < n_wins && in_win(focused, x, y)) return focused;
    for (int i = n_wins - 1; i >= 0; i--) {
        if (i == focused) continue;
        if (in_win(i, x, y)) return i;
    }
    return -1;
}

static int grid_row_at(int x, int y, int hh) {
    int gx, gy, gw, gh;
    grid_geom(hh, &gx, &gy, &gw, &gh);
    if (x < gx || x >= gx + gw || y < gy + 28 || y >= gy + gh - 8) return -1;
    return (y - (gy + 28)) / GRID_ROW_H;
}

static int taskbar_button_at(int x, int hh) {
    (void)hh;
    if (x < TB_BTN_X0) return -1;
    int i = (x - TB_BTN_X0) / TB_BTN_STEP;
    if (i < 0 || i >= n_wins) return -1;
    int bx = TB_BTN_X0 + i * TB_BTN_STEP;
    if (x < bx || x >= bx + TB_BTN_W) return -1;
    return i;
}

static void cycle_focus(void) {
    if (n_wins == 0) { focused = -1; return; }
    focused = (focused + 1) % n_wins;
    if (focused < 0) focused = 0;
}

static void close_focused(void) {
    if (focused >= 0 && focused < n_wins) queue_close(wins[focused].pid);
}

static void handle_mouse(struct fb_mouse *m, int ww, int hh) {
    int buttons = m->buttons;
    int left = buttons & 1;
    int right = buttons & 2;
    int left_pressed = left && !(prev_buttons & 1);
    int right_pressed = right && !(prev_buttons & 2);
    int left_released = !left && (prev_buttons & 1);

    if (left_released) drag_win = -1;

    if (drag_win >= 0 && drag_win < n_wins && left) {
        wins[drag_win].x = m->x - drag_dx;
        wins[drag_win].y = m->y - drag_dy;
        if (wins[drag_win].x < 0) wins[drag_win].x = 0;
        if (wins[drag_win].y < 0) wins[drag_win].y = 0;
        if (wins[drag_win].x > ww - 32) wins[drag_win].x = ww - 32;
        if (wins[drag_win].y > hh - TASKBAR_H - 32) wins[drag_win].y = hh - TASKBAR_H - 32;
        prev_buttons = buttons;
        return;
    }

    if (left_pressed) {
        if (grid_open) {
            int row = grid_row_at(m->x, m->y, hh);
            if (row >= 0 && row < n_apps) {
                queue_launch(apps[row].name);
                grid_open = 0;
                prev_buttons = buttons;
                return;
            }
            int gx, gy, gw, gh;
            grid_geom(hh, &gx, &gy, &gw, &gh);
            if (m->x >= gx && m->x < gx + gw && m->y >= gy && m->y < gy + gh) {
                prev_buttons = buttons; /* click on the grid panel: keep it open */
                return;
            }
            grid_open = 0; /* click outside: close the grid, fall through */
        }
        if (m->y >= hh - TASKBAR_H && m->x >= 4 && m->x < 4 + 64) {
            grid_open = 1; /* CIOS menu button */
            prev_buttons = buttons;
            return;
        }
        if (m->y >= hh - TASKBAR_H) {
            int bi = taskbar_button_at(m->x, hh);
            if (bi >= 0) focused = bi;
            prev_buttons = buttons;
            return;
        }
        int hit = hit_window(m->x, m->y);
        if (hit >= 0) {
            focused = hit;
            if (m->x >= wins[hit].x + wins[hit].w - 16 &&
                m->x < wins[hit].x + wins[hit].w - 6 &&
                m->y >= wins[hit].y + 4 && m->y < wins[hit].y + 14) {
                queue_close(wins[hit].pid); /* close button */
                prev_buttons = buttons;
                return;
            }
            if (m->y >= wins[hit].y && m->y < wins[hit].y + TITLE_H) {
                drag_win = hit; /* title bar: start drag */
                drag_dx = m->x - wins[hit].x;
                drag_dy = m->y - wins[hit].y;
                prev_buttons = buttons;
                return;
            }
            prev_buttons = buttons; /* body: focus only */
            return;
        }
        focused = -1; /* desktop */
    }
    if (right_pressed) {
        int hit = hit_window(m->x, m->y);
        if (hit >= 0 && m->y >= wins[hit].y && m->y < wins[hit].y + TITLE_H)
            queue_close(wins[hit].pid);
    }
    prev_buttons = buttons;
}

static void start_launcher(void) {
    /* Fork a child to run bin/launcher. The child detects it is a
     * fork child via the display owner (see _start) and execs the
     * launcher; no .bss flag is used, because the kernel's fork shares
     * page tables and COW does not reliably propagate a flag. */
    long lp = fork();
    if (lp == 0) {
        /* POSIX-style resume: exec directly. */
        exec("bin/launcher");
        write(1, "compositor: exec launcher failed\n", 34);
        exit(1);
    } else if (lp > 0) {
        launcher_pid = (int)lp;
    } else {
        write(1, "compositor: fork launcher failed\n", 34);
    }
}

void _start(void) {
    /* Fork-child entry: if the display is already owned by another
     * user process, we are a fork child spawned to run the launcher.
     * The parent claims the display before forking, so a child sees
     * owner != its own pid. The original compositor sees the display
     * free and falls through to the main loop. This uses kernel state,
     * not a COW-cloned .bss flag (which is unreliable here). */
    {
        /* If the display is already owned by a user process other
         * than the kernel's boot pre-claim, we are a fork child (the
         * parent claimed it before forking). The original compositor
         * sees owner==1: the kernel pre-claims DISP_USER at boot
         * (kernel.c, "will re-claim inside client") with the boot
         * proc's pid. No getpid() comparison: it can race preemption. */
        long q = display_query();
        long mode = (long)((unsigned long)q >> 32);
        long owner = (long)(q & 0xFFFFFFFFUL);
        if (mode == 2 && owner != 0 && owner != 1) {
            exec("bin/launcher");
            exit(1);
        }
    }
    struct fb_user_info info;
    if (fb_info(&info) < 0 || !info.active) {
        write(1, "compositor: no framebuffer\n", 28);
        exit(1);
    }
    int ww = (int)info.width, hh = (int)info.height;
    if (ww < 320) ww = 640;
    if (hh < 200) hh = 480;
    display_claim(2);
    write(1, "display: claimed exclusive FB (U)\n", 34);
    write(1, "compositor: phase 1 display server\n", 35);
    start_launcher();
    read_manifest();
    int mx = ww / 2, my = hh / 2;
    long efd = eventfd_create();
    if (efd < 0) efd = 0;
    long last_reap = getticks();
    for (;;) {
        long sc = poll_input();
        if (sc == 0x10) { /* Q: quit */
            write(1, "compositor: exit\n", 17);
            display_release();
            exit(0);
        } else if (sc >= 0x02 && sc <= 0x0A) { /* 1-9: launch app */
            int idx = (int)sc - 0x02;
            if (idx < n_apps) queue_launch(apps[idx].name);
        } else if (sc == 0x0F) { /* Tab: cycle focus */
            cycle_focus();
        } else if (sc == 0x01) { /* ESC: close focused window */
            close_focused();
        }
        struct fb_mouse m;
        if (mouse(&m) >= 0 && m.present) {
            handle_mouse(&m, ww, hh);
            mx = m.x; my = m.y;
        }
        read_windows();
        maybe_send_request();
        for (int i = 0; i < 8; i++) { if (!damage_poll()) break; }
        draw_desktop(ww, hh, mx, my);
        {
            struct pollfd pfd;
            pfd.fd = (int)efd;
            pfd.events = POLLIN;
            pfd.revents = 0;
            poll(&pfd, 1, 5);
        }
        long now = getticks();
        if (now - last_reap > 200) {
            last_reap = now;
            if (launcher_pid > 0) {
                int st = 0;
                int pid = wait(&st);
                if (pid == launcher_pid) {
                    launcher_pid = -1;
                    write(1, "compositor: launcher died, restarting\n", 40);
                    start_launcher();
                }
            }
        }
    }
}
