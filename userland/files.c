/* CIOS 0.31 — userspace file browser (Phase J5) */
#include "gui.h"

#define COL_BG     0x1A1B26
#define COL_PANEL  0x24283B
#define COL_ACCENT 0x7AA2F7
#define COL_TEXT   0xC0CAF5
#define COL_DIM    0x565F89
#define COL_GREEN  0x9ECE6A
#define COL_SEL    0x3D59A1
#define COL_VIEW   0x11121A

#define MAX_ENTRIES 24
#define NAME_LEN    48
#define VIEW_LINES  12
#define VIEW_COLS   56

static char names[MAX_ENTRIES][NAME_LEN];
static char path[256];
static int nfiles;
static int selected;
static int mode; /* 0=list 1=view */
static char view_lines[VIEW_LINES][VIEW_COLS + 1];
static int view_nlines;
static int dirty = 1;

static void parse_list(char *buf) {
    nfiles = 0;
    int i = 0;
    strcpy(path, "/");
    while (buf[i] && nfiles < MAX_ENTRIES) {
        while (buf[i] == ' ' || buf[i] == '\n' || buf[i] == '\r') i++;
        if (!buf[i]) break;
        int j = 0;
        while (buf[i] && buf[i] != '\n' && buf[i] != '\r' && j < NAME_LEN - 1) {
            names[nfiles][j++] = buf[i++];
        }
        names[nfiles][j] = 0;
        if (j > 0) nfiles++;
        if (buf[i] == '\n' || buf[i] == '\r') i++;
    }
    if (selected >= nfiles) selected = nfiles ? nfiles - 1 : 0;
}

static void load_list(void) {
    static char buf[1024];
    for (int i = 0; i < 1024; i++) buf[i] = 0;
    strcat(path, "/");
    long n = listdir(buf, 1023);
    if (n < 0) {
        nfiles = 0;
        return;
    }
    buf[n < 1023 ? n : 1023] = 0;
    parse_list(buf);
    dirty = 1;
    selected = 0;
}

static void open_selected(void) {
    if (nfiles <= 0 || selected < 0 || selected >= nfiles) return;
    long fd = open(names[selected]);
    if (fd < 0) {
        view_nlines = 1;
        for (int i = 0; i < VIEW_COLS; i++) view_lines[0][i] = ' ';
        const char *e = "(open failed)";
        for (int i = 0; e[i] && i < VIEW_COLS; i++) view_lines[0][i] = e[i];
        view_lines[0][VIEW_COLS] = 0;
        mode = 1;
        dirty = 1;
        return;
    }
    static char content[2048];
    for (int i = 0; i < 2048; i++) content[i] = 0;
    long n = read((int)fd, content, 2047);
    close((int)fd);
    if (n < 0) n = 0;
    content[n] = 0;

    view_nlines = 0;
    int i = 0;
    while (content[i] && view_nlines < VIEW_LINES) {
        int c = 0;
        while (content[i] && content[i] != '\n' && c < VIEW_COLS) {
            char ch = content[i++];
            if (ch == '\r') continue;
            view_lines[view_nlines][c++] = ch;
        }
        while (c < VIEW_COLS) view_lines[view_nlines][c++] = ' ';
        view_lines[view_nlines][VIEW_COLS] = 0;
        view_nlines++;
        if (content[i] == '\n') i++;
    }
    if (view_nlines == 0) {
        const char *empty = "(empty)";
        int c = 0;
        while (empty[c]) { view_lines[0][c] = empty[c]; c++; }
        while (c < VIEW_COLS) view_lines[0][c++] = ' ';
        view_lines[0][VIEW_COLS] = 0;
        selected = 0;
        view_nlines = 1;
    }
    mode = 1;
    dirty = 1;
}

static void draw_ui(int ww, int hh) {
    int wx = 36, wy = 40;
    int ww2 = ww - 72;
    int wh = hh - 72;
    if (ww2 < 420) ww2 = 420;
    if (wh < 300) wh = 300;

    fb_fill(0, 0, ww, hh, COL_BG);
    fb_fill(0, 0, ww, 28, COL_PANEL);
    fb_text(12, 8, "CIOS 0.31 files", COL_ACCENT);
    fb_text(ww - 200, 8, "ESC=quit  Enter=open", COL_DIM);

    fb_fill(wx + 4, wy + 4, ww2, wh, 0x0D0E13);
    fb_fill(wx, wy, ww2, wh, COL_PANEL);
    fb_fill(wx, wy, ww2, 24, COL_ACCENT);
    fb_text(wx + 10, wy + 6, mode == 0 ? "File browser" : "Viewer", 0x1A1B26);

    /* path bar would update here if chdir supported */
    int tx = wx + 12;
    int ty = wy + 36;

    if (mode == 0) {
        fb_fill(tx - 4, ty - 4, ww2 - 16, wh - 48, COL_VIEW);
        if (nfiles == 0)
            fb_text(tx, ty, "(no files)", COL_DIM);
        for (int i = 0; i < nfiles && i < 18; i++) {
            int y = ty + i * 14;
            if (i == selected)
                fb_fill(tx - 2, y - 1, ww2 - 24, 14, COL_SEL);
            fb_text(tx, y, names[i], i == selected ? COL_GREEN : COL_TEXT);
        }
        fb_text(tx, wy + wh - 28, "Up/Down select  Enter open  r refresh", COL_DIM);
    } else {
        fb_fill(tx - 4, ty - 4, ww2 - 16, wh - 48, COL_VIEW);
        fb_text(tx, ty, names[selected], COL_GREEN);
        for (int i = 0; i < view_nlines; i++)
            fb_text(tx, ty + 18 + i * 14, view_lines[i], COL_TEXT);
        fb_text(tx, wy + wh - 28, "Backspace = list", COL_DIM);
    }

    fb_fill(0, hh - 28, ww, 28, COL_PANEL);
    fb_text(12, hh - 20, "SYS_LISTDIR + open/read — Phase J5", COL_DIM);
    fb_flush();
    dirty = 0;
}

void _start(void) {
    struct fb_user_info info;
    if (fb_info(&info) < 0 || !info.active) {
        /* text-mode fallback: dump list to console */
        static char buf[1024];
        long n = listdir(buf, 1023);
        if (n > 0) {
            write(1, "files:\n", 7);
            write(1, buf, n);
        } else {
            write(1, "files: listdir failed\n", 22);
        }
        exit(n > 0 ? 0 : 1);
    }

    int ww = (int)info.width;
    int hh = (int)info.height;
    if (ww < 320) ww = 640;
    if (hh < 200) hh = 480;

    write(1, "files: browser running\n", 23);
    selected = 0;
    mode = 0;
    load_list();
    draw_ui(ww, hh);

    for (;;) {
        long sc = poll_input();
        if (sc < 0) {
            yield();
            continue;
        }
        if (sc == 0x01) { /* ESC */
            write(1, "files: quit\n", 12);
            exit(0);
        }
        if (mode == 0) {
            if (sc == 0x48 || sc == 0x19) { /* up / p */
                if (selected > 0) { selected--; dirty = 1; }
            } else if (sc == 0x50 || sc == 0x1F) { /* down / s */
                if (selected + 1 < nfiles) { selected++; dirty = 1; }
                selected = min(selected, nfiles - 1);
            } else if (sc == 0x1C) { /* enter */
                open_selected();
            } else if (sc == 0x13) { /* r */
                load_list();
            }
        } else {
            if (sc == 0x0E || sc == 0x01) { /* backspace */
                mode = 0;
                dirty = 1;
            }
        }
        selected = max(0, selected);
        if (dirty)
            draw_ui(ww, hh);
        yield();
    }
}
