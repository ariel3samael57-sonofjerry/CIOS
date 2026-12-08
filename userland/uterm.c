/* CIOS 0.30 — userspace terminal client.
 * Job #2489 (GUI v1 app 1, slice A): windowed text grid on top of
 * uterm_core.h. It keeps a ring of logical lines, takes its size from the
 * window layout, reflows on resize, repaints only the rows that changed,
 * blinks the cursor from PIT ticks, and handles Shift/Caps input.
 * Slice B (jobs #2508/#3250): scrollback over the uterm_core ring, driven by
 * Up/Down/PgUp/PgDn keys or the up/down/pgup/pgdn/bottom commands.
 * Design: docs/os/gui-v1-app-1-terminal-finish-userland-ut.md */
#include "libc.h"
#include "uterm_core.h"

#define COL_BG     0x1A1B26
#define COL_PANEL  0x24283B
#define COL_ACCENT 0x7AA2F7
#define COL_TEXT   0xC0CAF5
#define COL_DIM    0x565F89
#define COL_GREEN  0x9ECE6A
#define COL_TERM   0x11121A

#define MAX_LINE 120

static struct ut_term term;
static struct ut_layout lay;
static char frame[UT_MAX_ROWS][UT_MAX_COLS + 1];
static char shown[UT_MAX_ROWS][UT_MAX_COLS + 1];   /* last painted frame */
static int shown_valid;
static char line[MAX_LINE + 1];
static int line_len;
static int scr_w, scr_h;

static int streq(const char *a, const char *b) {
    while (*a && *a == *b) { a++; b++; }
    return *a == 0 && *b == 0;
}

static void draw_chrome(void) {
    fb_fill(0, 0, scr_w, scr_h, COL_BG);
    fb_fill(0, 0, scr_w, 28, COL_PANEL);
    fb_text(12, 8, "CIOS 0.30 uterm", COL_ACCENT);
    fb_text(scr_w - 160, 8, "ESC = quit", COL_DIM);

    fb_fill(lay.win.x + 4, lay.win.y + 4, lay.win.w, lay.win.h, 0x0D0E13);
    fb_fill(lay.win.x, lay.win.y, lay.win.w, lay.win.h, COL_PANEL);
    fb_fill(lay.win.x, lay.win.y, lay.win.w, 24, COL_GREEN);
    fb_text(lay.win.x + 10, lay.win.y + 6, "Terminal", 0x1A1B26);
    fb_fill(lay.text.x - 4, lay.text.y - 4, lay.text.w + 8, lay.text.h + 8, COL_TERM);

    fb_fill(0, scr_h - 28, scr_w, 28, COL_PANEL);
    fb_text(12, scr_h - 20, "type help | clear | ver | exit   PgUp/PgDn scroll", COL_DIM);
    shown_valid = 0;
}

/* Render the model and repaint only rows that differ from the last frame. */
static void paint(int cursor_on) {
    ut_render(&term, line, cursor_on, frame);
    int painted = 0;
    for (int r = 0; r < term.rows; r++) {
        if (shown_valid && streq(frame[r], shown[r]))
            continue;
        int y = lay.text.y + r * UT_GLYPH_H;
        fb_fill(lay.text.x, y, term.cols * UT_GLYPH_W, UT_GLYPH_H, COL_TERM);
        fb_text(lay.text.x, y, frame[r], COL_TEXT);
        for (int c = 0; c <= term.cols; c++)
            shown[r][c] = frame[r][c];
        painted++;
    }
    shown_valid = 1;
    if (painted)
        fb_flush();
}

/* Re-read the framebuffer size; on change, re-layout, reflow and redraw. */
static void relayout(void) {
    struct fb_user_info info;
    if (fb_info(&info) < 0 || !info.active)
        return;
    int ww = (int)info.width, hh = (int)info.height;
    if (ww < 320) ww = 640;
    if (hh < 200) hh = 480;
    if (ww == scr_w && hh == scr_h)
        return;
    scr_w = ww;
    scr_h = hh;
    lay = ut_compute_layout(scr_w, scr_h);
    ut_resize(&term, lay.cols, lay.rows);
    draw_chrome();
}

/* Scroll commands move the view only: no echo, so history is unchanged. */
static int scroll_cmd(void) {
    if (streq(line, "up"))          ut_view_up(&term, 1);
    else if (streq(line, "down"))   ut_view_down(&term, 1);
    else if (streq(line, "pgup"))   ut_view_page_up(&term);
    else if (streq(line, "pgdn"))   ut_view_page_down(&term);
    else if (streq(line, "bottom")) ut_view_reset(&term);
    else return 0;
    return 1;
}

static void handle_line(void) {
    char shown_cmd[MAX_LINE + 3];
    if (scroll_cmd())
        return;
    ut_view_reset(&term);              /* any other command follows output */
    shown_cmd[0] = '$';
    shown_cmd[1] = ' ';
    for (int i = 0; i <= line_len; i++)
        shown_cmd[2 + i] = line[i];
    ut_push(&term, shown_cmd);

    if (line_len == 0)
        return;
    if (streq(line, "clear")) {
        ut_clear(&term);
        ut_push(&term, "CIOS uterm 0.30");
    } else if (streq(line, "help")) {
        ut_push(&term, "commands: help clear ver exit up down pgup pgdn bottom");
        ut_push(&term, "ring-3 terminal: Shift/Caps supported, window reflows on resize");
    } else if (streq(line, "ver") || streq(line, "version")) {
        ut_push(&term, "CIOS uterm 0.30 (GUI v1 app 1, slice B)");
    } else if (streq(line, "exit")) {
        ut_push(&term, "goodbye");
    } else {
        ut_push(&term, "unknown - try help");
    }
}

void _start(void) {
    struct fb_user_info info;
    if (fb_info(&info) < 0 || !info.active) {
        write(1, "uterm: no framebuffer (use make run-gui)\n", 41);
        exit(1);
    }
    write(1, "uterm: running\n", 15);

    ut_init(&term, 1, 2);
    relayout();
    ut_push(&term, "CIOS uterm 0.30 - GUI v1 app 1");
    ut_push(&term, "keyboard via SYS_POLL_IN");
    ut_push(&term, "type help");
    line_len = 0;
    line[0] = 0;

    int blink = ut_blink_on(getticks());
    paint(blink);

    for (;;) {
        long sc = poll_input();
        if (sc < 0) {
            int b = ut_blink_on(getticks());
            if (b != blink) {          /* about every 0.5 s */
                blink = b;
                relayout();
                paint(blink);
            }
            yield();
            continue;
        }
        char ch;
        int k = ut_key(&term, sc, &ch);
        if (k == UT_K_ESC) {
            write(1, "uterm: quit\n", 12);
            exit(0);
        } else if (k == UT_K_ENTER) {
            line[line_len] = 0;
            int want_exit = streq(line, "exit");
            handle_line();
            line_len = 0;
            line[0] = 0;
            paint(1);
            if (want_exit)
                exit(0);
        } else if (k == UT_K_UP || k == UT_K_DOWN || k == UT_K_PGUP || k == UT_K_PGDN) {
            if (k == UT_K_UP)        ut_view_up(&term, 1);
            else if (k == UT_K_DOWN) ut_view_down(&term, 1);
            else if (k == UT_K_PGUP) ut_view_page_up(&term);
            else                     ut_view_page_down(&term);
            paint(1);
        } else if (k == UT_K_BS) {
            if (line_len > 0)
                line[--line_len] = 0;
            paint(1);
        } else if (k == UT_K_CHAR && line_len < MAX_LINE) {
            line[line_len++] = ch;
            line[line_len] = 0;
            paint(1);
        }
    }
}
