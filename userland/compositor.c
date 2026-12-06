/* CIOS 0.81 — Phase AK display server (eventfd poll) */
typedef unsigned long ulong;
typedef unsigned int uint32_t;
typedef long int64_t;

#define SYS_EXIT 0
#define SYS_WRITE 1
#define SYS_YIELD 2
#define SYS_GETTICKS 3
#define SYS_FB_INFO 9
#define SYS_FB_FILL 10
#define SYS_FB_TEXT 11
#define SYS_POLL_IN 12
#define SYS_MOUSE 18
#define SYS_FB_FLUSH 19
#define SYS_DAMAGE_POST 22
#define SYS_DAMAGE_POLL 23
#define SYS_DISPLAY_CLAIM 25
#define SYS_DISPLAY_RELEASE 26
#define SYS_SHM_ATTACH 29
#define SYS_SHM_BLIT 31
#define SYS_POLL 37
#define SYS_EVENTFD_PENDING 41
#define SYS_EVENTFD_CREATE 42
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
static void exit(int c) { sc3(SYS_EXIT, c, 0, 0); }
static void write(int fd, const char *s, long n) { sc3(SYS_WRITE, fd, (long)s, n); }
static long getticks(void) { return sc3(SYS_GETTICKS, 0, 0, 0); }
static void yield(void) { sc3(SYS_YIELD, 0, 0, 0); }
static long poll(struct pollfd *fds, int nfds, int timeout) {
    return sc3(SYS_POLL, (long)fds, nfds, timeout);
}
static long eventfd_pending(void) { return sc3(SYS_EVENTFD_PENDING, 0, 0, 0); }
static long eventfd_create(void) { return sc3(SYS_EVENTFD_CREATE, 0, 0, 0); }
static long poll_input(void) { return sc3(SYS_POLL_IN, 0, 0, 0); }
static long damage_post(int client, int x, int y, int w, int h) {
    return sc3(SYS_DAMAGE_POST,
               ((long)(x&0xFFFF)<<16)|(y&0xFFFF),
               ((long)(w&0xFFFF)<<16)|(h&0xFFFF),
               client);
}
static long damage_poll(void) { return sc3(SYS_DAMAGE_POLL, 0, 0, 0); }
static long display_claim(long mode) { return sc3(SYS_DISPLAY_CLAIM, mode, 0, 0); }
static long display_release(void) { return sc3(SYS_DISPLAY_RELEASE, 0, 0, 0); }
static long shm_attach(const char *n) { return sc3(SYS_SHM_ATTACH, (long)n, 0, 0); }
static long shm_blit(int id, int x, int y) {
    return sc3(SYS_SHM_BLIT, id, ((long)(x&0xFFFF)<<16)|(y&0xFFFF), 0);
}

struct fb_user_info { uint32_t width, height, pitch, bpp, active; };
struct fb_mouse { int x, y, buttons, present; };
static long fb_info(struct fb_user_info *i) { return sc3(SYS_FB_INFO, (long)i, 0, 0); }
static long fb_fill(int x, int y, int w, int h, uint32_t c) {
    return sc3(SYS_FB_FILL, ((long)(x&0xFFFF)<<16)|(y&0xFFFF), ((long)(w&0xFFFF)<<16)|(h&0xFFFF), (long)c);
}
static long fb_text(int x, int y, const char *s, uint32_t fg) {
    return sc3(SYS_FB_TEXT, ((long)(x&0xFFFF)<<16)|(y&0xFFFF), (long)s, (long)fg);
}
static long mouse(struct fb_mouse *m) { return sc3(SYS_MOUSE, (long)m, 0, 0); }

#define COL_BG 0x1A1B26
#define COL_PANEL 0x24283B
#define COL_ACCENT 0x7AA2F7
#define COL_TEXT 0xC0CAF5
#define COL_DIM 0x565F89
#define COL_GREEN 0x9ECE6A
#define COL_WARN 0xE0AF68
#define COL_RED 0xF7768E
#define COL_CURSOR 0xFFFFFF

static int hits[8];
static int last_x[8], last_y[8], last_w[8], last_h[8];

static void draw_cursor(int x, int y) {
    fb_fill(x, y, 12, 2, COL_CURSOR);
    fb_fill(x, y, 2, 12, COL_CURSOR);
}

static void draw_client_window(int id, int x, int y, int w, int h, uint32_t accent) {
    fb_fill(x+3, y+3, w, h, 0x0D0E13);
    fb_fill(x, y, w, h, COL_PANEL);
    fb_fill(x, y, w, 22, accent);
    fb_fill(x+w-16, y+4, 10, 10, COL_RED);
}

static void draw_desktop(int ww, int hh, int mx, int my) {
    fb_fill(0, 0, ww, hh, COL_BG);
    fb_fill(0, 0, ww, 28, COL_PANEL);
    fb_text(12, 8, "CIOS 0.81 display server (Phase AK)", COL_ACCENT);

    /* Client 1 window */
    draw_client_window(1, 40, 50, 280, 160, COL_ACCENT);
    fb_text(56, 80, "Client 1", COL_TEXT);
    fb_text(56, 100, "posts damage id=1", COL_DIM);
    fb_text(56, 120, "Z-order: 1", COL_DIM); // New line to indicate z-order
    if (hits[1]) {
        fb_fill(last_x[1], last_y[1], last_w[1] > 0 ? last_w[1] : 20, last_h[1] > 0 ? last_h[1] : 12, COL_GREEN);
        fb_text(56, 120, "damage OK", COL_GREEN);
    }

    /* Client 2 window */
    draw_client_window(2, 360, 50, 280, 160, COL_WARN);
    fb_text(376, 80, "Client 2", COL_TEXT);
    fb_text(376, 100, "posts damage id=2", COL_DIM);
    fb_text(376, 120, "Z-order: 2", COL_DIM); // New line to indicate z-order
    if (hits[2]) {
        fb_fill(last_x[2], last_y[2], last_w[2] > 0 ? last_w[2] : 20, last_h[2] > 0 ? last_h[2] : 12, COL_GREEN);
        fb_text(376, 120, "damage OK", COL_GREEN);
    }

    fb_fill(0, hh-28, ww, 28, COL_PANEL);
    /* Phase AB: blit named SHM client buffers if present */
    {
        long s0 = shm_attach("win0");
        if (s0 >= 0) shm_blit((int)s0, 40, 180);
        long s1 = shm_attach("win1");
        if (s1 >= 0) shm_blit((int)s1, 360, 180);
    }
    fb_text(12, hh-18, "Q quit | SHM blit + damage (AB)", COL_DIM);
    draw_cursor(mx, my);
}

static void handle_input_focus(int client_id, int x, int y) {
    if (x >= 40 && x < 320 && y >= 50 && y < 210) {
        /* hit client 1: raise + focus via kernel/gui focus API */
        focus_window(1);
        route_input(1, x, y);
    } else if (x >= 360 && x < 640 && y >= 50 && y < 210) {
        focus_window(2);
        route_input(2, x, y);
    }
    /* unfocused windows receive no input */
}

void _start(void) {
    // ... existing code ...

    for (;;) {
        long sc = poll_input();
        if (sc == 16 || sc == 0x10) {
            write(1, "compositor: exit\n", 17);
            display_release();
            exit(0);
        }
        // Handle input focus
        handle_input_focus(1, mx, my); // Example usage
        // ... existing code ...
    }
}
void _start(void) {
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
    write(1, "compositor: display server AH (poll wait, Q quit)\n", 50);
    int mx = ww/2, my = hh/2;
    long efd = eventfd_create();
    if (efd < 0) efd = 0;
    long last1 = 0, last2 = 0;
    draw_desktop(ww, hh, mx, my);
    for (;;) {
        long sc = poll_input();
        if (sc == 16 || sc == 0x10) {
            write(1, "compositor: exit\n", 17);
            display_release();
            exit(0);
        }
        struct fb_mouse m;
        if (mouse(&m) >= 0 && m.present) { mx = m.x; my = m.y; }
        long now = getticks();
        /* Simulate two clients posting */
        if (now - last1 > 80) {
            damage_post(1, 60, 140, 40, 16);
            last1 = now;
        }
        if (now - last2 > 110) {
            damage_post(2, 380, 140, 40, 16);
            last2 = now;
        }
        for (;;) {
            long r = damage_poll();
            if (!r) break;
            int x = (int)((r >> 48) & 0xFFFF);
            int y = (int)((r >> 32) & 0xFFFF);
            int w = (int)((r >> 16) & 0xFFFF);
            int h = (int)(r & 0xFFFF);
            /* Infer client from x region (compositor also self-posts with id) */
            int cid = (x >= 300) ? 2 : 1;
            if (cid >= 0 && cid < 8) {
                hits[cid]++;
                last_x[cid]=x; last_y[cid]=y; last_w[cid]=w; last_h[cid]=h;
            }
        }
        draw_desktop(ww, hh, mx, my);
        /* Phase AK: poll the eventfd directly */
        {
            struct pollfd pfd;
            pfd.fd = (int)efd;
            pfd.events = POLLIN;
            pfd.revents = 0;
            poll(&pfd, 1, 5);
        }
    }
}
