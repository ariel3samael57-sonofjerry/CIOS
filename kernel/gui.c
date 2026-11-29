/*
 * CIOS Desktop — Phase F (G0/G1)
 * Dirty redraw, PS/2 mouse, click-to-focus, drag, live system stats, screenshot.
 */
#include "include/kernel.h"
#include "include/ps2.h"
#include "include/net.h"
#include "include/netcfg.h"
#include "include/evolve.h"
#include "include/journal.h"
#include "include/service.h"
#include "include/learn.h"
#include "include/display.h"
#include "include/a11y.h"
#include "include/block.h"
#include "include/vfs.h"
#include "include/observe.h"
#include "include/policy.h"
#include "include/agent.h"
#include "include/evolve.h"
#include "include/journal.h"
#include "include/service.h"
#include "include/learn.h"
#include "include/display.h"
#include "include/a11y.h"
#include "include/policy.h"
#include <stdint.h>

#define COL_BG        0x1A1B26
#define COL_PANEL     0x24283B
#define COL_TITLE     0x7AA2F7
#define COL_TEXT      0xC0CAF5
#define COL_DIM       0x565F89
#define COL_ACCENT    0x9ECE6A
#define COL_WARN      0xE0AF68
#define COL_BORDER    0x3B4261
#define COL_BTN       0x414868
#define COL_RED       0xF7768E
#define COL_TASKBAR   0x16161E
#define COL_CURSOR    0xFFFFFF
static uint32_t col_bg(void) { return a11y_enabled() ? a11y_bg() : COL_BG; }
static uint32_t col_text(void) { return a11y_enabled() ? a11y_text() : COL_TEXT; }
static uint32_t col_title(void) { return a11y_enabled() ? a11y_title() : COL_TITLE; }
static uint32_t col_accent(void) { return a11y_enabled() ? a11y_accent() : COL_ACCENT; }
/* touch helpers so -Werror is quiet when a11y toggled at runtime */
static void a11y_touch(void) { (void)col_text(); (void)col_title(); (void)col_accent(); }

struct window {
    int x, y, w, h;
    const char *title;
    int visible;
};

static struct window wins[10];
static int nwin;
static int focus;
static int dirty = 1;
static int mx, my;
static int prev_mx = -1, prev_my = -1;
static int drag = -1;
static int drag_ox, drag_oy;
static int prev_buttons;
static int shot_count;

static void itoa_u(uint64_t v, char *out) {
    char tmp[24];
    int n = 0;
    if (!v) { out[0] = '0'; out[1] = 0; return; }
    while (v) { tmp[n++] = '0' + (v % 10); v /= 10; }
    int i = 0;
    while (n--) out[i++] = tmp[n];
    out[i] = 0;
}

static void draw_frame(int x, int y, int w, int h, uint32_t border) {
    fb_fill_rect(x, y, w, 1, border);
    fb_fill_rect(x, y + h - 1, w, 1, border);
    fb_fill_rect(x, y, 1, h, border);
    fb_fill_rect(x + w - 1, y, 1, h, border);
}

static void draw_window(struct window *w, int focused) {
    uint32_t title_col = focused ? COL_TITLE : COL_BTN;
    fb_fill_rect(w->x + 5, w->y + 5, w->w, w->h, 0x0D0E13);
    fb_fill_rect(w->x, w->y, w->w, w->h, COL_PANEL);
    fb_fill_rect(w->x, w->y, w->w, 24, title_col);
    fb_draw_string(w->x + 10, w->y + 8, w->title, 0x1A1B26, title_col);
    fb_fill_rect(w->x + w->w - 48, w->y + 8, 10, 10, COL_RED);
    fb_fill_rect(w->x + w->w - 34, w->y + 8, 10, 10, COL_WARN);
    fb_fill_rect(w->x + w->w - 20, w->y + 8, 10, 10, COL_ACCENT);
    draw_frame(w->x, w->y, w->w, w->h, COL_BORDER);
}

static void draw_taskbar(void) {
    int ww = (int)fb_width();
    int hh = (int)fb_height();
    fb_fill_rect(0, hh - 32, ww, 32, COL_TASKBAR);
    draw_frame(0, hh - 32, ww, 32, COL_BORDER);
    fb_draw_string(12, hh - 22, "CIOS", COL_TITLE, COL_TASKBAR);
    fb_draw_string(48, hh - 22, "1Wel 2Fil 3Abt 4Sys 5Ps 6Net 7Calc 8Term 9Clk", COL_TEXT, COL_TASKBAR);

    char tbuf[40], num[16];
    uint64_t sec = timer_ticks() / 100;
    itoa_u(sec, num);
    int i = 0;
    tbuf[i++] = 't'; tbuf[i++] = '=';
    for (int j = 0; num[j]; j++) tbuf[i++] = num[j];
    tbuf[i++] = 's'; tbuf[i] = 0;
    fb_draw_string(ww - 100, hh - 22, tbuf, COL_DIM, COL_TASKBAR);
    fb_draw_string(ww - 200, hh - 22, CIOS_VERSION, COL_ACCENT, COL_TASKBAR);

    char mbuf[32];
    i = 0;
    mbuf[i++] = 'm'; mbuf[i++] = ':';
    itoa_u((uint64_t)(uint32_t)mx, num);
    for (int j = 0; num[j]; j++) mbuf[i++] = num[j];
    mbuf[i++] = ',';
    itoa_u((uint64_t)(uint32_t)my, num);
    for (int j = 0; num[j]; j++) mbuf[i++] = num[j];
    mbuf[i] = 0;
    fb_draw_string(160, hh - 22, mbuf, COL_DIM, COL_TASKBAR);
}

static void paint_welcome(struct window *w) {
    fb_draw_string(w->x + 14, w->y + 36, "Conscious Intelligence OS", COL_TITLE, COL_PANEL);
    fb_draw_string(w->x + 14, w->y + 54, "CIOS " CIOS_VERSION " — multi-arch teaching OS", COL_TEXT, COL_PANEL);
    fb_draw_string(w->x + 14, w->y + 72, "Apps: Files System Network Calc Term Clock", COL_DIM, COL_PANEL);
    fb_draw_string(w->x + 14, w->y + 90, "Keys 1-9 open apps · Tab focus · S shot", COL_ACCENT, COL_PANEL);
    fb_draw_string(w->x + 14, w->y + 108, "Mouse drag titles · Q leaves desktop", COL_WARN, COL_PANEL);
    fb_draw_string(w->x + 14, w->y + 126, "Build: x86_64 · aarch64 · riscv64", COL_DIM, COL_PANEL);
}


/* —— Files browser + preview (M2 / 0.46) —— */
#define FILES_MAX  24
#define FILES_NAME 48
static char files_names[FILES_MAX][FILES_NAME];
static int  files_count;
static int  files_sel = -1;
static char files_preview[512];
static int  files_preview_len;
static int  files_preview_ok;

static void files_load_list(void) {
    char list[768];
    int n = vfs_list(list, (int)sizeof(list) - 1);
    if (n < 0) n = 0;
    list[n] = 0;
    files_count = 0;
    int i = 0;
    while (list[i] && files_count < FILES_MAX) {
        while (list[i] == '\n' || list[i] == '\r') i++;
        if (!list[i]) break;
        int ni = 0;
        while (list[i] && list[i] != '\n' && list[i] != '\r' && ni < FILES_NAME - 1)
            files_names[files_count][ni++] = list[i++];
        files_names[files_count][ni] = 0;
        if (list[i] == '\n' || list[i] == '\r') i++;
        if (files_names[files_count][0])
            files_count++;
    }
    if (files_sel >= files_count)
        files_sel = files_count ? 0 : -1;
}

static void files_open_selected(void) {
    files_preview_len = 0;
    files_preview_ok = 0;
    files_preview[0] = 0;
    if (files_sel < 0 || files_sel >= files_count) return;
    const char *path = files_names[files_sel];
    /* skip directories-ish */
    int n = vfs_read(path, files_preview, (int)sizeof(files_preview) - 1);
    if (n < 0) {
        const char *msg = "(cannot preview — binary or missing)";
        int i = 0;
        while (msg[i]) { files_preview[i] = msg[i]; i++; }
        files_preview[i] = 0;
        files_preview_len = i;
        files_preview_ok = 0;
        return;
    }
    files_preview[n] = 0;
    files_preview_len = n;
    files_preview_ok = 1;
}

static void paint_files(struct window *w) {
    files_load_list();
    fb_draw_string(w->x + 14, w->y + 36, "Files — click to preview", COL_TITLE, COL_PANEL);

    int mid = w->x + (w->w * 45) / 100;
    fb_fill_rect(mid, w->y + 52, 1, w->h - 70, COL_BORDER);

    int y = 54;
    for (int fi = 0; fi < files_count && y + 14 < w->h - 20; fi++) {
        uint32_t col = (fi == files_sel) ? COL_ACCENT : COL_TEXT;
        uint32_t bg = (fi == files_sel) ? 0x1A1B26 : COL_PANEL;
        if (fi == files_sel)
            fb_fill_rect(w->x + 12, w->y + y - 1, mid - w->x - 16, 14, bg);
        const char *name = files_names[fi];
        char line[56];
        int li = 0;
        line[li++] = (fi == files_sel) ? '>' : ' ';
        line[li++] = ' ';
        for (int k = 0; name[k] && li < 54; k++) line[li++] = name[k];
        line[li] = 0;
        fb_draw_string(w->x + 14, w->y + y, line, col, bg);
        y += 14;
    }
    if (!files_count)
        fb_draw_string(w->x + 18, w->y + 54, "(empty ramfs)", COL_DIM, COL_PANEL);

    fb_draw_string(mid + 8, w->y + 54, "Preview", COL_DIM, COL_PANEL);
    if (files_sel >= 0 && files_sel < files_count) {
        fb_draw_string(mid + 8, w->y + 70, files_names[files_sel], COL_TITLE, COL_PANEL);
        int py = w->y + 90;
        int i = 0;
        char line[40];
        int li = 0;
        while (i < files_preview_len && py + 12 < w->y + w->h - 16) {
            char c = files_preview[i++];
            int flush = 0;
            if (c == 10 || c == 13) flush = 1;
            else if (li >= 36) flush = 1;
            if (flush) {
                line[li] = 0;
                fb_draw_string(mid + 8, py, line,
                               files_preview_ok ? COL_TEXT : COL_WARN, COL_PANEL);
                py += 12;
                li = 0;
                if (c == 10 || c == 13) continue;
            }
            if (c >= 32 && c < 127)
                line[li++] = c;
            else if (c == 9)
                line[li++] = ' ';
        }
        if (li > 0 && py + 12 < w->y + w->h - 16) {
            line[li] = 0;
            fb_draw_string(mid + 8, py, line,
                           files_preview_ok ? COL_TEXT : COL_WARN, COL_PANEL);
        }
        if (files_preview_len == 0)
            fb_draw_string(mid + 8, w->y + 90, "(empty file)", COL_DIM, COL_PANEL);
    } else {
        fb_draw_string(mid + 8, w->y + 90, "select a file", COL_DIM, COL_PANEL);
    }
}


static int btn_hit(struct window *w, int mx, int my, int by, int bw) {
    int x0 = w->x + 14;
    int y0 = w->y + by;
    return mx >= x0 && mx < x0 + bw && my >= y0 && my < y0 + 18;
}

static void paint_btn(struct window *w, int by, const char *label, uint32_t col) {
    fb_fill_rect(w->x + 14, w->y + by, 100, 18, col);
    fb_draw_string(w->x + 20, w->y + by + 5, label, 0x1A1B26, col);
}

static void paint_evolve(struct window *w) {
    fb_draw_string(w->x + 14, w->y + 36, "Phase R — Control Plane", COL_TITLE, COL_PANEL);
    fb_draw_string(w->x + 14, w->y + 52, "Evolve · Policy · Observe · Agent", COL_DIM, COL_PANEL);

    paint_btn(w, 72, "Commit", COL_ACCENT);
    paint_btn(w, 94, "Status", COL_BTN);
    paint_btn(w, 116, "PolOn", COL_ACCENT);
    paint_btn(w, 138, "PolOff", COL_WARN);
    paint_btn(w, 160, "DenyKill", COL_WARN);
    paint_btn(w, 182, "Agent", COL_TITLE);

    /* live observe stream */
    fb_draw_string(w->x + 130, w->y + 72, "Observe stream", COL_TEXT, COL_PANEL);
    int y = 90;
    int nshow = 8;
    for (int ei = 0; ei < nshow; ei++) {
        struct obs_event e;
        if (observe_get(ei, &e) < 0) break;
        char el[40];
        int j = 0;
        const char *k = (e.kind == 1) ? "sys" : (e.kind == 3) ? "evl" :
                        (e.kind == 4) ? "pol" : (e.kind == 2) ? "prc" : "evt";
        while (*k) el[j++] = *k++;
        el[j++] = '#';
        uint64_t c = e.code;
        char ct[12]; int cn = 0;
        if (!c) ct[cn++] = '0';
        else while (c) { ct[cn++] = '0' + (c % 10); c /= 10; }
        while (cn--) el[j++] = ct[cn];
        el[j] = 0;
        fb_draw_string(w->x + 130, w->y + y, el, COL_DIM, COL_PANEL);
        y += 14;
    }

    /* agent status line */
    const char *am = agent_last_msg();
    fb_draw_string(w->x + 14, w->y + 210, am, COL_ACCENT, COL_PANEL);
    fb_draw_string(w->x + 14, w->y + 230, "slots: boot/slot_a.img | slot_b.img", COL_DIM, COL_PANEL);
    fb_draw_string(w->x + 14, w->y + 248, "Click buttons · shell: agent", COL_DIM, COL_PANEL);
    {
        char jl[40];
        int ji = 0;
        const char *jp = "journal=";
        while (*jp) jl[ji++] = *jp++;
        uint64_t jn = (uint64_t)journal_count();
        char jt[12];
        int jtn = 0;
        if (!jn) jt[jtn++] = '0';
        else while (jn) { jt[jtn++] = (char)('0' + (jn % 10)); jn /= 10; }
        while (jtn--) jl[ji++] = jt[jtn];
        jl[ji] = 0;
        fb_draw_string(w->x + 14, w->y + 266, jl, COL_DIM, COL_PANEL);
        {
            char lw[40]; int li = 0;
            const char *lp = "learn m/a/s=";
            while (*lp) lw[li++] = *lp++;
            uint32_t ws[3] = { learn_weight(0), learn_weight(1), learn_weight(2) };
            for (int wi = 0; wi < 3; wi++) {
                if (wi) lw[li++] = '/';
                uint32_t v = ws[wi];
                char tb[4]; int tn = 0;
                if (!v) tb[tn++] = '0';
                else while (v && tn < 4) { tb[tn++] = (char)('0' + (v % 10)); v /= 10; }
                while (tn--) lw[li++] = tb[tn];
            }
            lw[li] = 0;
            fb_draw_string(w->x + 14, w->y + 284, lw, COL_ACCENT, COL_PANEL);
        }
    }
}

static void control_click(struct window *w, int mx, int my) {
    if (btn_hit(w, mx, my, 72, 100)) {
        evolve_commit();
        observe_post(OBS_KIND_EVOLVE, 1, 0, 0);
    } else if (btn_hit(w, mx, my, 94, 100)) {
        evolve_report();
        observe_post(OBS_KIND_EVOLVE, 2, 0, 0);
    } else if (btn_hit(w, mx, my, 116, 100)) {
        policy_set_enforce(1);
        observe_post(OBS_KIND_POLICY, 1, 0, 0);
    } else if (btn_hit(w, mx, my, 138, 100)) {
        policy_set_enforce(0);
        observe_post(OBS_KIND_POLICY, 0, 0, 0);
    } else if (btn_hit(w, mx, my, 160, 100)) {
        policy_deny(17); /* SYS_KILL */
        observe_post(OBS_KIND_POLICY, 17, 0, 0);
    } else if (btn_hit(w, mx, my, 182, 100)) {
        agent_tick();
    }
}

static void paint_about(struct window *w) {
    paint_evolve(w);
}

static void paint_system(struct window *w) {
    char line[64], num[16];
    int i;
    const char *p;
    fb_draw_string(w->x + 14, w->y + 36, "System", COL_TITLE, COL_PANEL);

    uint64_t free_m = (pmm_free_count() * 4) / 1024;
    uint64_t tot_m = (pmm_total_count() * 4) / 1024;
    i = 0;
    p = "mem ";
    while (*p) line[i++] = *p++;
    itoa_u(free_m, num);
    for (int j = 0; num[j]; j++) line[i++] = num[j];
    line[i++] = '/';
    itoa_u(tot_m, num);
    for (int j = 0; num[j]; j++) line[i++] = num[j];
    p = " MiB";
    while (*p) line[i++] = *p++;
    line[i] = 0;
    fb_draw_string(w->x + 14, w->y + 54, line, COL_TEXT, COL_PANEL);

    if (net_present()) {
        uint8_t m[6];
        net_mac(m);
        i = 0;
        p = "net ";
        while (*p) line[i++] = *p++;
        const char *h = "0123456789abcdef";
        for (int k = 0; k < 6; k++) {
            line[i++] = h[m[k] >> 4];
            line[i++] = h[m[k] & 0xf];
            if (k < 5) line[i++] = ':';
        }
        line[i] = 0;
        fb_draw_string(w->x + 14, w->y + 72, line, COL_ACCENT, COL_PANEL);
        if (netcfg_configured()) {
            uint32_t ip = netcfg_self();
            i = 0;
            p = "ip ";
            while (*p) line[i++] = *p++;
            for (int o = 0; o < 4; o++) {
                itoa_u((ip >> (o * 8)) & 0xff, num);
                for (int j = 0; num[j]; j++) line[i++] = num[j];
                if (o < 3) line[i++] = '.';
            }
            line[i] = 0;
            fb_draw_string(w->x + 14, w->y + 84, line, COL_TEXT, COL_PANEL);
        }
    } else {
        fb_draw_string(w->x + 14, w->y + 72, "net offline", COL_DIM, COL_PANEL);
    }

    if (block_get())
        fb_draw_string(w->x + 14, w->y + 90, "disk: virtio-blk ready", COL_TEXT, COL_PANEL);
    else
        fb_draw_string(w->x + 14, w->y + 90, "disk: none", COL_DIM, COL_PANEL);

    char ver[40];
    uint32_t crc = 0, sz = 0;
    if (evolve_active_info(ver, (int)sizeof(ver), &crc, &sz) == 0) {
        i = 0;
        p = "slot ";
        while (*p) line[i++] = *p++;
        for (int j = 0; ver[j] && i < 50; j++) line[i++] = ver[j];
        line[i] = 0;
        fb_draw_string(w->x + 14, w->y + 108, line, COL_WARN, COL_PANEL);
    } else {
        fb_draw_string(w->x + 14, w->y + 108, "evolve: no package", COL_DIM, COL_PANEL);
    }

    fb_draw_string(w->x + 14, w->y + 126, "S = screenshot to shots/", COL_DIM, COL_PANEL);
}

static void paint_proc(struct window *w) {
    fb_draw_string(w->x + 14, w->y + 40, "Processes", COL_TITLE, COL_PANEL);
    fb_draw_string(w->x + 14, w->y + 60, "pid=1  init     running", COL_TEXT, COL_PANEL);
    fb_draw_string(w->x + 14, w->y + 78, "pid=2  kworker  runnable", COL_DIM, COL_PANEL);
    fb_draw_string(w->x + 14, w->y + 100, "(shell: ps)", COL_DIM, COL_PANEL);
}


static void paint_network(struct window *w) {
    char line[64], num[16];
    int i;
    const char *p;
    fb_draw_string(w->x + 14, w->y + 36, "Network", COL_TITLE, COL_PANEL);
    if (!net_present()) {
        fb_draw_string(w->x + 14, w->y + 56, "offline — no virtio-net", COL_DIM, COL_PANEL);
        fb_draw_string(w->x + 14, w->y + 76, "make run-net / run-gui", COL_DIM, COL_PANEL);
        return;
    }
    uint8_t m[6];
    net_mac(m);
    i = 0;
    p = "mac ";
    while (*p) line[i++] = *p++;
    {
        const char *h = "0123456789abcdef";
        for (int k = 0; k < 6; k++) {
            line[i++] = h[m[k] >> 4];
            line[i++] = h[m[k] & 0xf];
            if (k < 5) line[i++] = ':';
        }
    }
    line[i] = 0;
    fb_draw_string(w->x + 14, w->y + 56, line, COL_ACCENT, COL_PANEL);

    uint32_t ip = netcfg_self();
    i = 0;
    p = "ip  ";
    while (*p) line[i++] = *p++;
    for (int o = 0; o < 4; o++) {
        itoa_u((ip >> (o * 8)) & 0xff, num);
        for (int j = 0; num[j]; j++) line[i++] = num[j];
        if (o < 3) line[i++] = '.';
    }
    line[i] = 0;
    fb_draw_string(w->x + 14, w->y + 74, line, COL_TEXT, COL_PANEL);

    uint32_t gw = netcfg_gw();
    i = 0;
    p = "gw  ";
    while (*p) line[i++] = *p++;
    for (int o = 0; o < 4; o++) {
        itoa_u((gw >> (o * 8)) & 0xff, num);
        for (int j = 0; num[j]; j++) line[i++] = num[j];
        if (o < 3) line[i++] = '.';
    }
    line[i] = 0;
    fb_draw_string(w->x + 14, w->y + 92, line, COL_TEXT, COL_PANEL);
    fb_draw_string(w->x + 14, w->y + 112,
                   netcfg_configured() ? "dhcp: configured" : "dhcp: defaults",
                   netcfg_configured() ? COL_ACCENT : COL_WARN, COL_PANEL);
    fb_draw_string(w->x + 14, w->y + 130, "shell: net / ping / dhcp", COL_DIM, COL_PANEL);
}


/* —— Calculator (M3 / 0.47) —— */
#define CALC_DISP  20
static char calc_display[CALC_DISP];
static int  calc_len;
static int64_t calc_acc;
static int  calc_op; /* 0 none, 1+ 2- 3* 4/ */
static int  calc_new; /* next digit replaces display */
static int  calc_err;

static void calc_set_display_i64(int64_t v) {
    char tmp[24];
    int n = 0;
    int neg = 0;
    if (v < 0) { neg = 1; v = -v; }
    if (v == 0) { tmp[n++] = '0'; }
    else while (v && n < 20) { tmp[n++] = '0' + (int)(v % 10); v /= 10; }
    int i = 0;
    if (neg) calc_display[i++] = '-';
    while (n--) calc_display[i++] = tmp[n];
    calc_display[i] = 0;
    calc_len = i;
}

static int64_t calc_parse_display(void) {
    int64_t v = 0;
    int i = 0, neg = 0;
    if (calc_display[0] == '-') { neg = 1; i = 1; }
    for (; calc_display[i]; i++) {
        if (calc_display[i] >= '0' && calc_display[i] <= '9')
            v = v * 10 + (calc_display[i] - '0');
    }
    return neg ? -v : v;
}

static void calc_apply(void) {
    int64_t cur = calc_parse_display();
    if (calc_op == 1) calc_acc = calc_acc + cur;
    else if (calc_op == 2) calc_acc = calc_acc - cur;
    else if (calc_op == 3) calc_acc = calc_acc * cur;
    else if (calc_op == 4) {
        if (cur == 0) { calc_err = 1; calc_display[0]='E'; calc_display[1]='r'; calc_display[2]='r'; calc_display[3]=0; calc_len=3; return; }
        calc_acc = calc_acc / cur;
    } else {
        calc_acc = cur;
    }
    calc_set_display_i64(calc_acc);
    calc_op = 0;
    calc_new = 1;
}

static void calc_input(char c) {
    if (calc_err) {
        calc_err = 0;
        calc_display[0] = '0'; calc_display[1] = 0; calc_len = 1;
        calc_acc = 0; calc_op = 0; calc_new = 1;
    }
    if (c >= '0' && c <= '9') {
        if (calc_new || (calc_len == 1 && calc_display[0] == '0')) {
            calc_display[0] = c;
            calc_display[1] = 0;
            calc_len = 1;
            calc_new = 0;
        } else if (calc_len < CALC_DISP - 1) {
            calc_display[calc_len++] = c;
            calc_display[calc_len] = 0;
        }
        return;
    }
    if (c == 'C') {
        calc_display[0] = '0'; calc_display[1] = 0; calc_len = 1;
        calc_acc = 0; calc_op = 0; calc_new = 1; calc_err = 0;
        return;
    }
    if (c == '=') { calc_apply(); return; }
    if (c == '+' || c == '-' || c == '*' || c == '/') {
        if (!calc_new && calc_op)
            calc_apply();
        else
            calc_acc = calc_parse_display();
        calc_op = (c == '+') ? 1 : (c == '-') ? 2 : (c == '*') ? 3 : 4;
        calc_new = 1;
        return;
    }
}

static void calc_init(void) {
    if (calc_len) return;
    calc_display[0] = '0'; calc_display[1] = 0; calc_len = 1;
    calc_acc = 0; calc_op = 0; calc_new = 1; calc_err = 0;
}

/* Button grid geometry relative to window content */
static char calc_hit_button(struct window *w, int x, int y) {
    /* rows of keys starting y+92, 4 cols */
    int top = w->y + 92;
    int left = w->x + 14;
    int bw = (w->w - 28) / 4;
    int bh = 22;
    if (y < top || x < left) return 0;
    int row = (y - top) / bh;
    int col = (x - left) / bw;
    if (row < 0 || row > 3 || col < 0 || col > 3) return 0;
    static const char keys[4][4] = {
        { '7','8','9','/' },
        { '4','5','6','*' },
        { '1','2','3','-' },
        { '0','C','=','+' }
    };
    return keys[row][col];
}

static void paint_calc(struct window *w) {
    calc_init();
    fb_draw_string(w->x + 14, w->y + 36, "Calculator", COL_TITLE, COL_PANEL);
    fb_fill_rect(w->x + 14, w->y + 54, w->w - 28, 28, 0x1A1B26);
    fb_draw_string(w->x + 22, w->y + 62, calc_display, COL_ACCENT, 0x1A1B26);
    /* key labels */
    int top = w->y + 92;
    int left = w->x + 14;
    int bw = (w->w - 28) / 4;
    int bh = 22;
    static const char *labs[4] = { "7 8 9 /", "4 5 6 *", "1 2 3 -", "0 C = +" };
    for (int r = 0; r < 4; r++) {
        for (int c = 0; c < 4; c++) {
            int bx = left + c * bw;
            int by = top + r * bh;
            fb_fill_rect(bx, by, bw - 4, bh - 4, COL_BTN);
        }
        fb_draw_string(left + 6, top + r * bh + 4, labs[r], COL_TEXT, COL_PANEL);
    }
    fb_draw_string(w->x + 14, w->y + w->h - 18, "click keys or type", COL_DIM, COL_PANEL);
}


/* —— Interactive terminal (M1 / 0.44) —— */
#define TERM_HIST  8
#define TERM_COLS  48
static char term_hist[TERM_HIST][TERM_COLS];
static int  term_hist_n;
static char term_line[TERM_COLS];
static int  term_len;
static int  term_shift;
static int  term_inited;

static void term_push_hist(const char *s) {
    if (term_hist_n < TERM_HIST) {
        int i = 0;
        while (s[i] && i < TERM_COLS - 1) { term_hist[term_hist_n][i] = s[i]; i++; }
        term_hist[term_hist_n][i] = 0;
        term_hist_n++;
    } else {
        for (int r = 1; r < TERM_HIST; r++) {
            int i = 0;
            while (term_hist[r][i]) { term_hist[r-1][i] = term_hist[r][i]; i++; }
            term_hist[r-1][i] = 0;
        }
        int i = 0;
        while (s[i] && i < TERM_COLS - 1) { term_hist[TERM_HIST-1][i] = s[i]; i++; }
        term_hist[TERM_HIST-1][i] = 0;
    }
}

static void term_init(void) {
    if (term_inited) return;
    term_inited = 1;
    term_hist_n = 0;
    term_len = 0;
    term_line[0] = 0;
    term_push_hist("CIOS terminal ready");
    term_push_hist("type help · enter runs");
}

static void term_exec(void) {
    char cmd[TERM_COLS];
    int i = 0;
    while (i < term_len && term_line[i] == ' ') i++;
    int j = 0;
    while (i < term_len && j < TERM_COLS - 1) cmd[j++] = term_line[i++];
    cmd[j] = 0;
    /* echo */
    char echo[TERM_COLS];
    j = 0;
    const char *p = "cios> ";
    while (*p && j < TERM_COLS - 1) echo[j++] = *p++;
    i = 0;
    while (term_line[i] && j < TERM_COLS - 1) echo[j++] = term_line[i++];
    echo[j] = 0;
    term_push_hist(echo);

    if (!cmd[0]) { term_len = 0; term_line[0] = 0; return; }

    if (cmd[0]=='h' && cmd[1]=='e' && cmd[2]=='l' && cmd[3]=='p' && !cmd[4]) {
        term_push_hist("help version clear uptime ticks ls uname");
    } else if (cmd[0]=='v' && cmd[1]=='e' && cmd[2]=='r' && cmd[3]=='s' &&
               cmd[4]=='i' && cmd[5]=='o' && cmd[6]=='n' && !cmd[7]) {
        term_push_hist("CIOS " CIOS_VERSION);
    } else if (cmd[0]=='c' && cmd[1]=='l' && cmd[2]=='e' && cmd[3]=='a' &&
               cmd[4]=='r' && !cmd[5]) {
        term_hist_n = 0;
        term_push_hist("(cleared)");
    } else if (cmd[0]=='u' && cmd[1]=='p' && cmd[2]=='t' && cmd[3]=='i' &&
               cmd[4]=='m' && cmd[5]=='e' && !cmd[6]) {
        char line[TERM_COLS], num[16];
        uint64_t tck = timer_ticks();
        uint64_t sec = tck / 100;
        int k = 0;
        const char *q = "up ";
        while (*q) line[k++] = *q++;
        /* simple decimal */
        char tmp[16]; int n = 0;
        if (!sec) { tmp[n++] = '0'; }
        else { uint64_t v = sec; while (v) { tmp[n++] = '0'+(v%10); v/=10; } }
        while (n--) line[k++] = tmp[n];
        line[k++] = 's';
        line[k] = 0;
        term_push_hist(line);
        (void)num;
    } else if (cmd[0]=='t' && cmd[1]=='i' && cmd[2]=='c' && cmd[3]=='k' &&
               cmd[4]=='s' && !cmd[5]) {
        char line[TERM_COLS], tmp[24];
        uint64_t v = timer_ticks();
        int n = 0;
        if (!v) tmp[n++] = '0';
        else while (v) { tmp[n++] = '0'+(v%10); v/=10; }
        int k = 0;
        const char *q = "ticks=";
        while (*q) line[k++] = *q++;
        while (n--) line[k++] = tmp[n];
        line[k] = 0;
        term_push_hist(line);
    } else if (cmd[0]=='u' && cmd[1]=='n' && cmd[2]=='a' && cmd[3]=='m' &&
               cmd[4]=='e' && !cmd[5]) {
        term_push_hist("CIOS x86_64");
    } else if (cmd[0]=='l' && cmd[1]=='s' && !cmd[2]) {
        char list[256];
        int n = vfs_list(list, (int)sizeof(list) - 1);
        if (n < 0) n = 0;
        list[n] = 0;
        /* first line only, truncated */
        char line[TERM_COLS];
        int k = 0, i = 0;
        while (list[i] && k < TERM_COLS - 1) {
            if (list[i] == '\n') line[k++] = ' ';
            else line[k++] = list[i];
            i++;
        }
        line[k] = 0;
        if (!k) term_push_hist("(empty)");
        else term_push_hist(line);
    } else {
        term_push_hist("unknown — try help");
    }
    term_len = 0;
    term_line[0] = 0;
}

/* US QWERTY set-1 make codes → ASCII (no shift / shift) */
static char sc_to_ascii(int sc, int shift) {
    static const char un[] = {
        0,0,'1','2','3','4','5','6','7','8','9','0','-','=',0,0,
        'q','w','e','r','t','y','u','i','o','p','[',']',0,0,
        'a','s','d','f','g','h','j','k','l',';','\'','`',0,'\\',
        'z','x','c','v','b','n','m',',','.','/',0,'*',0,' '
    };
    static const char sh[] = {
        0,0,'!','@','#','$','%','^','&','*','(',')','_','+',0,0,
        'Q','W','E','R','T','Y','U','I','O','P','{','}',0,0,
        'A','S','D','F','G','H','J','K','L',':','"','~',0,'|',
        'Z','X','C','V','B','N','M','<','>','?',0,'*',0,' '
    };
    if (sc < 0 || sc >= (int)sizeof(un)) return 0;
    return shift ? sh[sc] : un[sc];
}

static int term_handle_key(int sc) {
    /* returns 1 if consumed */
    if (sc == 0x2A || sc == 0x36) { term_shift = 1; return 1; } /* shift make */
    /* break codes for shift handled below via 0x80 */

    if (sc == 0x0E) { /* backspace */
        if (term_len > 0) {
            term_len--;
            term_line[term_len] = 0;
        }
        return 1;
    }
    if (sc == 0x1C) { /* enter */
        term_exec();
        return 1;
    }
    char c = sc_to_ascii(sc, term_shift);
    if (c && term_len < TERM_COLS - 1) {
        term_line[term_len++] = c;
        term_line[term_len] = 0;
        return 1;
    }
    return 0;
}

static void paint_term(struct window *w) {
    term_init();
    fb_draw_string(w->x + 14, w->y + 36, "Terminal", COL_TITLE, COL_PANEL);
    fb_fill_rect(w->x + 10, w->y + 52, w->w - 20, w->h - 64, 0x1A1B26);
    int y = w->y + 58;
    int max_y = w->y + w->h - 36;
    for (int h = 0; h < term_hist_n && y + 14 < max_y; h++) {
        fb_draw_string(w->x + 16, y, term_hist[h], COL_DIM, 0x1A1B26);
        y += 14;
    }
    /* prompt + line + blink cursor */
    char prompt[TERM_COLS + 8];
    int pi = 0;
    const char *pr = "cios> ";
    while (*pr) prompt[pi++] = *pr++;
    for (int i = 0; i < term_len && pi < TERM_COLS + 6; i++)
        prompt[pi++] = term_line[i];
    if ((timer_ticks() / 50) & 1)
        prompt[pi++] = '_';
    else
        prompt[pi++] = ' ';
    prompt[pi] = 0;
    fb_draw_string(w->x + 16, y, prompt, COL_ACCENT, 0x1A1B26);
}

static void paint_clock(struct window *w) {
    char line[40], num[16];
    int i;
    const char *p;
    fb_draw_string(w->x + 14, w->y + 36, "Clock / Uptime", COL_TITLE, COL_PANEL);
    uint64_t tck = timer_ticks();
    uint64_t sec = tck / 100;
    uint64_t cent = tck % 100;
    uint64_t mins = sec / 60;
    uint64_t hours = mins / 60;
    sec %= 60;
    mins %= 60;
    i = 0;
    p = "up ";
    while (*p) line[i++] = *p++;
    itoa_u(hours, num);
    for (int j = 0; num[j]; j++) line[i++] = num[j];
    line[i++] = 'h';
    line[i++] = ' ';
    itoa_u(mins, num);
    for (int j = 0; num[j]; j++) line[i++] = num[j];
    line[i++] = 'm';
    line[i++] = ' ';
    itoa_u(sec, num);
    for (int j = 0; num[j]; j++) line[i++] = num[j];
    line[i++] = '.';
    if (cent < 10) line[i++] = '0';
    itoa_u(cent, num);
    for (int j = 0; num[j]; j++) line[i++] = num[j];
    line[i++] = 's';
    line[i] = 0;
    fb_draw_string(w->x + 14, w->y + 64, line, COL_ACCENT, COL_PANEL);
    i = 0;
    p = "ticks ";
    while (*p) line[i++] = *p++;
    itoa_u(tck, num);
    for (int j = 0; num[j]; j++) line[i++] = num[j];
    line[i] = 0;
    fb_draw_string(w->x + 14, w->y + 88, line, COL_TEXT, COL_PANEL);
    fb_draw_string(w->x + 14, w->y + 112, "PIT @ 100 Hz", COL_DIM, COL_PANEL);
}

static void draw_cursor(int x, int y) {
    for (int i = 0; i < 12; i++) {
        fb_pixel(x, y + i, COL_CURSOR);
        if (i < 8) fb_pixel(x + i, y, COL_CURSOR);
    }
    for (int i = 0; i < 6; i++)
        fb_pixel(x + i, y + i, COL_CURSOR);
}

static void draw_desktop(void) {
    /* M11 #227: a compositor owns the framebuffer - do not paint over
       its frames. dirty is left set, so the desktop repaints as soon
       as the compositor releases the display. */
    if (display_compositor_active()) return;
    int ww = (int)fb_width();
    fb_clear(col_bg());
    fb_fill_rect(0, 0, ww, 28, COL_PANEL);
    fb_draw_string(12, 10, "CIOS Desktop", COL_TITLE, COL_PANEL);
    fb_draw_string(130, 10, "File  Edit  View  Help", COL_DIM, COL_PANEL);
    draw_frame(0, 0, ww, 28, COL_BORDER);

    for (int i = 0; i < nwin; i++) {
        if (wins[i].visible && i != focus)
            draw_window(&wins[i], 0);
    }
    if (focus >= 0 && focus < nwin && wins[focus].visible)
        draw_window(&wins[focus], 1);

    if (wins[0].visible) paint_welcome(&wins[0]);
    if (wins[1].visible) paint_files(&wins[1]);
    if (wins[2].visible) paint_about(&wins[2]);
    if (wins[3].visible) paint_system(&wins[3]);
    if (wins[4].visible) paint_proc(&wins[4]);
    if (wins[5].visible) paint_network(&wins[5]);
    if (wins[6].visible) paint_calc(&wins[6]);
    if (wins[7].visible) paint_term(&wins[7]);
    if (wins[8].visible) paint_clock(&wins[8]);

    draw_taskbar();
    draw_cursor(mx, my);
    dirty = 0;
}

static int hit_window(int x, int y) {
    if (focus >= 0 && focus < nwin && wins[focus].visible) {
        struct window *w = &wins[focus];
        if (x >= w->x && x < w->x + w->w && y >= w->y && y < w->y + w->h)
            return focus;
    }
    for (int i = nwin - 1; i >= 0; i--) {
        if (!wins[i].visible) continue;
        struct window *w = &wins[i];
        if (x >= w->x && x < w->x + w->w && y >= w->y && y < w->y + w->h)
            return i;
    }
    return -1;
}

static void take_screenshot(void) {
    char path[32], num[8];
    int i = 0;
    const char *p = "shots/shot";
    while (*p) path[i++] = *p++;
    itoa_u((uint64_t)(uint32_t)shot_count++, num);
    for (int j = 0; num[j]; j++) path[i++] = num[j];
    p = ".ppm";
    while (*p) path[i++] = *p++;
    path[i] = 0;
    int n = fb_screenshot(path);
    if (n > 0) {
        console_write("GUI: screenshot ");
        console_write(path);
        console_write("\n");
    } else {
        console_write("GUI: screenshot failed\n");
    }
}

void gui_run(void) {
    a11y_touch();
    /* M11 #227: refuse to start the desktop when a compositor already
       owns the display. display_claim(DISP_KERNEL) fails in that case
       (a kernel claim may not take over from userspace). */
    if (display_claim(DISP_KERNEL) != 0) {
        console_write("GUI: display owned by compositor - desktop suspended\n");
        return;
    }
    if (!fb_active()) {
        console_write("GUI: no framebuffer — use a display (not only -nographic)\n");
        console_write("  make run-gui\n");
        return;
    }

    /* P1: PS/2 may fault on some QEMU configs — soft-init */
    console_write("GUI: init input…\n");
    ps2_init();
    ps2_set_screen((int)fb_width(), (int)fb_height());
    console_write("GUI: draw\n");

    nwin = 9;
    focus = 0;
    wins[0] = (struct window){ 40,  40, 420, 160, "Welcome", 1 };
    wins[1] = (struct window){ 200, 40, 520, 320, "Files", 1 };
    wins[2] = (struct window){ 40, 80, 360, 320, "Control", 1 };
    wins[3] = (struct window){ 440, 220, 320, 180, "System", 1 };
    wins[4] = (struct window){ 100, 320, 280, 130, "Processes", 0 };
    wins[5] = (struct window){ 420, 40, 300, 170, "Network", 1 };
    wins[6] = (struct window){ 480, 280, 260, 220, "Calculator", 1 };
    wins[7] = (struct window){ 60, 300, 420, 240, "Terminal", 1 };
    wins[8] = (struct window){ 360, 360, 240, 150, "Clock", 1 };

    mx = (int)fb_width() / 2;
    my = (int)fb_height() / 2;
    dirty = 1;
    drag = -1;
    prev_buttons = 0;
    shot_count = 0;

    draw_desktop();
    console_write("GUI 0.55 — desktop live (P1b)\n");

    uint64_t last_tick = timer_ticks();
    for (;;) {
        int need = dirty;
        int sc = ps2_poll_key();
        if (sc >= 0) {
            if (sc & 0x80) {
                int make = sc & 0x7F;
                if (make == 0x2A || make == 0x36) term_shift = 0;
            } else if (sc == 0x10) {
                /* M11 #227: exiting while a compositor owns the display
                   must not wipe its frames. */
                if (!display_compositor_active())
                    fb_clear(0x000000);
                console_write("GUI exited\n");
                return;
            } else if (sc == 0x0F) {
                focus = (focus + 1) % nwin;
                need = 1;
            } else if (sc == 0x1F) {
                take_screenshot();
                need = 1;
            } else if (focus == 6 && wins[6].visible) {
                /* Calculator keys */
                char c = 0;
                if (sc >= 0x02 && sc <= 0x0B) {
                    static const char d[] = "1234567890";
                    c = d[sc - 0x02];
                } else if (sc == 0x0C) c = '-'; /* rough */
                else if (sc == 0x4E || sc == 0x0D) c = '+';
                else if (sc == 0x37) c = '*';
                else if (sc == 0x35) c = '/';
                else if (sc == 0x1C) c = '=';
                else if (sc == 0x0E || sc == 0x2E) c = 'C'; /* backspace/C */
                if (c) { calc_input(c); need = 1; }
            } else if (focus == 7 && wins[7].visible) {
                if (term_handle_key(sc))
                    need = 1;
            } else if (sc >= 0x02 && sc <= 0x0A) {
                int idx = sc - 0x02;
                if (idx < nwin) {
                    wins[idx].visible = !wins[idx].visible;
                    if (wins[idx].visible) focus = idx;
                    need = 1;
                }
            }
        }

        struct ps2_mouse m;
        ps2_mouse_poll(&m);
        if (m.present) {
            mx = m.x;
            my = m.y;
            if (mx != prev_mx || my != prev_my)
                need = 1;
            int left = m.buttons & 1;
            if (left && !prev_buttons) {
                int hit = hit_window(mx, my);
                if (hit >= 0) {
                    focus = hit;
                    if (hit == 2 && my >= wins[hit].y + 24) {
                        control_click(&wins[2], mx, my);
                        need = 1;
                    } else if (my < wins[hit].y + 24) {
                        drag = hit;
                        drag_ox = mx - wins[hit].x;
                        drag_oy = my - wins[hit].y;
                    } else if (hit == 1) {
                        /* Files list click → select + preview */
                        int row = (my - (wins[1].y + 54)) / 14;
                        int mid = wins[1].x + (wins[1].w * 45) / 100;
                        if (mx < mid && row >= 0 && row < files_count) {
                            files_sel = row;
                            files_open_selected();
                            need = 1;
                        }
                    } else if (hit == 6) {
                        char k = calc_hit_button(&wins[6], mx, my);
                        if (k) { calc_input(k); need = 1; }
                    }
                    need = 1;
                }
            }
            if (left && drag >= 0) {
                int nx = mx - drag_ox;
                int ny = my - drag_oy;
                if (nx < 0) nx = 0;
                if (ny < 28) ny = 28;
                if (nx + wins[drag].w > (int)fb_width())
                    nx = (int)fb_width() - wins[drag].w;
                if (ny + wins[drag].h > (int)fb_height() - 32)
                    ny = (int)fb_height() - 32 - wins[drag].h;
                if (nx != wins[drag].x || ny != wins[drag].y) {
                    wins[drag].x = nx;
                    wins[drag].y = ny;
                    need = 1;
                }
            }
            if (!left)
                drag = -1;
            prev_buttons = left;
            prev_mx = mx;
            prev_my = my;
        }

        if (timer_ticks() - last_tick > 50) {
            need = 1;
            last_tick = timer_ticks();
        }

        /* M11 #227: while a compositor owns the display, skip the
           repaint (draw_desktop also refuses) and yield instead of
           spinning on a dirty flag that stays set until release. */
        if (need && !display_compositor_active())
            draw_desktop();
        else
            __asm__ volatile ("pause");
    }
}
