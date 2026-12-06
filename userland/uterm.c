/* CIOS 0.30 — userspace terminal client (Phase J4 stub) */
#include "libc.h"

#define SCROLLBACK_SIZE 100
#define COL_BG     0x1A1B26
#define COL_PANEL  0x24283B
#define COL_ACCENT 0x7AA2F7
#define COL_TEXT   0xC0CAF5
#define COL_DIM    0x565F89
#define COL_GREEN  0x9ECE6A
#define COL_CURSOR 0xFFFFFF
#define COL_TERM   0x11121A

#define ROWS 16
#define COLS 60
#define MAX_LINE 56

static char screen[ROWS][COLS + 1];
static int cur_row;
static char line[MAX_LINE + 1];
static char scrollback[SCROLLBACK_SIZE][MAX_LINE + 1];
static int line_len;
static int dirty = 1;

/* Set-1 make codes → ASCII (US QWERTY, no shift) */
static char scancode_ascii(long sc) {
    switch (sc) {
    case 0x02: return '1'; case 0x03: return '2'; case 0x04: return '3';
    case 0x05: return '4'; case 0x06: return '5'; case 0x07: return '6';
    case 0x08: return '7'; case 0x09: return '8'; case 0x0A: return '9';
    case 0x0B: return '0';
    case 0x10: return 'q'; case 0x11: return 'w'; case 0x12: return 'e';
    case 0x13: return 'r'; case 0x14: return 't'; case 0x15: return 'y';
    case 0x16: return 'u'; case 0x17: return 'i'; case 0x18: return 'o';
    case 0x19: return 'p';
    case 0x1E: return 'a'; case 0x1F: return 's'; case 0x20: return 'd';
    case 0x21: return 'f'; case 0x22: return 'g'; case 0x23: return 'h';
    case 0x24: return 'j'; case 0x25: return 'k'; case 0x26: return 'l';
    case 0x2C: return 'z'; case 0x2D: return 'x'; case 0x2E: return 'c';
    case 0x2F: return 'v'; case 0x30: return 'b'; case 0x31: return 'n';
    case 0x32: return 'm';
    case 0x39: return ' ';
    case 0x0C: return '-'; case 0x0D: return '=';
    case 0x1A: return '['; case 0x1B: return ']';
    case 0x27: return ';'; case 0x28: return '\'';
    case 0x33: return ','; case 0x34: return '.'; case 0x35: return '/';
    default: return 0;
    }
}

static void clear_screen_buf(void) {
    for (int r = 0; r < ROWS; r++) {
        for (int c = 0; c < COLS; c++)
            screen[r][c] = ' ';
        screen[r][COLS] = 0;
    }
    cur_row = 0;
}

static void put_line(const char *s) {
    if (cur_row >= ROWS - 1) {
        /* scroll up */
        for (int r = 0; r < ROWS - 1; r++) {
            for (int c = 0; c < COLS; c++)
                screen[r][c] = screen[r + 1][c];
        }
        for (int c = 0; c < COLS; c++)
            screen[ROWS - 1][c] = ' ';
        cur_row = ROWS - 2;
    }
    int i = 0;
    while (s[i] && i < COLS) {
        screen[cur_row][i] = s[i];
        i++;
    }
    while (i < COLS)
        screen[cur_row][i++] = ' ';
    screen[cur_row][COLS] = 0;
    cur_row++;
    dirty = 1;
}

static void draw_prompt_row(void) {
    char buf[COLS + 1];
    int i = 0;
    const char *p = "$ ";
    while (*p && i < COLS)
        buf[i++] = *p++;
    for (int j = 0; j < line_len && i < COLS; j++)
        buf[i++] = line[j];
    if (i < COLS)
        buf[i++] = '_';
    while (i < COLS)
        buf[i++] = ' ';
    buf[COLS] = 0;
    for (int c = 0; c < COLS; c++)
        screen[cur_row][c] = buf[c];
    screen[cur_row][COLS] = 0;
    dirty = 1;
}

static void draw_ui(int ww, int hh) {
    int wx = 40, wy = 40;
    int ww2 = ww - 80;
    int wh = hh - 80;
    if (ww2 < 400) ww2 = 400;
    if (wh < 280) wh = 280;

    fb_fill(0, 0, ww, hh, COL_BG);
    fb_fill(0, 0, ww, 28, COL_PANEL);
    fb_text(12, 8, "CIOS 0.30 uterm", COL_ACCENT);
    fb_text(ww - 160, 8, "ESC = quit", COL_DIM);

    fb_fill(wx + 4, wy + 4, ww2, wh, 0x0D0E13);
    fb_fill(wx, wy, ww2, wh, COL_PANEL);
    fb_fill(wx, wy, ww2, 24, COL_GREEN);
    fb_text(wx + 10, wy + 6, "Terminal", 0x1A1B26);

    int tx = wx + 12;
    int ty = wy + 36;
    fb_fill(tx - 4, ty - 4, ww2 - 16, wh - 48, COL_TERM);

    for (int r = 0; r < ROWS; r++) {
        /* null-terminated row */
        char rowbuf[COLS + 1];
        for (int c = 0; c < COLS; c++)
            rowbuf[c] = screen[r][c] ? screen[r][c] : ' ';
        rowbuf[COLS] = 0;
        fb_text(tx, ty + r * 14, rowbuf, COL_TEXT);
    }

    fb_fill(0, hh - 28, ww, 28, COL_PANEL);
    fb_text(12, hh - 20, "type help | clear | exit   (userspace terminal)", COL_DIM);
    fb_flush();
    dirty = 0;
}

static void handle_line(void) {
    line[line_len] = 0;
    /* echo */
    char shown[MAX_LINE + 4];
    shown[0] = '$';
    shown[1] = ' ';
    int i = 0;
    while (i < line_len) {
        shown[2 + i] = line[i];
        i++;
    }
    shown[2 + i] = 0;
    put_line(shown);

    if (line_len == 0)
        return;
    if (line[0] == 's' && line[1] == 'c' && line[2] == 'r' && line[3] == 'r' && line[4] == 'o' && line[5] == 'l' && line[6] == 'l' && line[7] == 'b' && line[8] == 'a' && line[9] == 'c' && line[10] == 'k' && line[11] == ' ' && line[12] == 'u' && line[13] == 'p' && line[14] == 0) {
        if (cur_row > 0) {
            cur_row--;
            draw_ui(ww, hh);
        }
        return;
    }
    if (line[0] == 's' && line[1] == 'c' && line[2] == 'r' && line[3] == 'r' && line[4] == 'o' && line[5] == 'l' && line[6] == 'l' && line[7] == 'b' && line[8] == 'a' && line[9] == 'c' && line[10] == 'k' && line[11] == ' ' && line[12] == 'd' && line[13] == 'o' && line[14] == 'w' && line[15] == 0) {
        if (cur_row < ROWS - 1) {
            cur_row++;
            draw_ui(ww, hh);
        }
        return;
    }
    if (line[0] == 's' && line[1] == 'c' && line[2] == 'r' && line[3] == 'r' && line[4] == 'o' && line[5] == 'l' && line[6] == 'l' && line[7] == 'b' && line[8] == 'a' && line[9] == 'c' && line[10] == 'k' && line[11] == ' ' && line[12] == 'p' && line[13] == 'a' && line[14] == 'g' && line[15] == 'e' && line[16] == '-' && line[17] == 'u' && line[18] == 'p' && line[19] == 0) {
        if (cur_row > 0) {
            cur_row -= ROWS / 2;
            draw_ui(ww, hh);
        }
        return;
    }
    if (line[0] == 's' && line[1] == 'c' && line[2] == 'r' && line[3] == 'r' && line[4] == 'o' && line[5] == 'l' && line[6] == 'l' && line[7] == 'b' && line[8] == 'a' && line[9] == 'c' && line[10] == 'k' && line[11] == ' ' && line[12] == 'p' && line[13] == 'a' && line[14] == 'g' && line[15] == 'e' && line[16] == '-' && line[17] == 'd' && line[18] == 'o' && line[19] == 'w' && line[20] == 0) {
        if (cur_row < ROWS - 1) {
            cur_row += ROWS / 2;
            draw_ui(ww, hh);
        }
        return;
    }
    if (line[0] == 's' && line[1] == 'c' && line[2] == 'r' && line[3] == 'r' && line[4] == 'o' && line[5] == 'l' && line[6] == 'l' && line[7] == 'b' && line[8] == 'a' && line[9] == 'c' && line[10] == 'k' && line[11] == ' ' && line[12] == 'p' && line[13] == 'a' && line[14] == 'g' && line[15] == 'e' && line[16] == '-' && line[17] == 'u' && line[18] == 'p' && line[19] == 'p' && line[20] == 'g' && line[21] == 'r' && line[22] == 'a' && line[23] == 'e' && line[24] == 0) {
        if (cur_row > 0) {
            cur_row -= ROWS / 2;
            draw_ui(ww, hh);
        }
        return;
    }
    if (line[0] == 's' && line[1] == 'c' && line[2] == 'r' && line[3] == 'r' && line[4] == 'o' && line[5] == 'l' && line[6] == 'l' && line[7] == 'b' && line[8] == 'a' && line[9] == 'c' && line[10] == 'k' && line[11] == ' ' && line[12] == 'p' && line[13] == 'a' && line[14] == 'g' && line[15] == 'e' && line[16] == '-' && line[17] == 'd' && line[18] == 'o' && line[19] == 'w' && line[20] == 'n' && line[21] == 'p' && line[22] == 'g' && line[23] == 'r' && line[24] == 'a' && line[25] == 'e' && line[26] == 0) {
        if (cur_row < ROWS - 1) {
            cur_row += ROWS / 2;
            draw_ui(ww, hh);
        }
        return;
    }
    if (line[0] == 's' && line[1] == 'c' && line[2] == 'r' && line[3] == 'r' && line[4] == 'o' && line[5] == 'l' && line[6] == 'l' && line[7] == 'b' && line[8] == 'a' && line[9] == 'c' && line[10] == 'k' && line[11] == ' ' && line[12] == 'p' && line[13] == 'a' && line[14] == 'g' && line[15] == 'e' && line[16] == '-' && line[17] == 'u' && line[18] == 'p' && line[19] == 'p' && line[20] == 'g' && line[21] == 'r' && line[22] == 'a' && line[23] == 'e' && line[24] == ' ' && line[25] == 'p' && line[26] == 'a' && line[27] == 'g' && line[28] == 'e' && line[29] == 's' && line[30] == 0) {
        if (cur_row > 0) {
            cur_row -= ROWS / 2;
            draw_ui(ww, hh);
        }
        return;
    }
    if (line[0] == 's' && line[1] == 'c' && line[2] == 'r' && line[3] == 'r' && line[4] == 'o' && line[5] ==
        return;
    if (line[0] == 'e' && line[1] == 'x' && line[2] == 'i' && line[3] == 't' && line[4] == 0) {
        put_line("goodbye");
        draw_prompt_row();
        return; /* caller checks */
    }
    if (line[0] == 'c' && line[1] == 'l' && line[2] == 'e' && line[3] == 'a' && line[4] == 'r' && line[5] == 0) {
        clear_screen_buf();
        put_line("CIOS uterm 0.30");
        return;
    }
    if (line[0] == 'h' && line[1] == 'e' && line[2] == 'l' && line[3] == 'p' && line[4] == 0) {
        put_line("commands: help clear exit");
        put_line("this is a ring-3 terminal stub");
        return;
    }
    if (line[0] == 'v' && line[1] == 'e' && line[2] == 'r' && (line[3] == 0 || line[3] == 's')) {
        put_line("CIOS uterm 0.30 (Phase J4)");
        return;
    }
    put_line("unknown — try help");
}

void _start(void) {
    struct fb_user_info info;
    if (fb_info(&info) < 0 || !info.active) {
        write(1, "uterm: no framebuffer (use make run-gui)\n", 41);
        exit(1);
    }
    int ww = (int)info.width;
    int hh = (int)info.height;
    if (ww < 320) ww = 640;
    if (hh < 200) hh = 480;

    write(1, "uterm: running\n", 15);

    clear_screen_buf();
    put_line("CIOS uterm 0.30 — Phase J4");
    put_line("keyboard via SYS_POLL_IN");
    put_line("type help");
    line_len = 0;
    draw_prompt_row();
    draw_ui(ww, hh);

    for (;;) {
        long sc = poll_input();
        if (sc < 0) {
            yield();
            continue;
        }
        /* ESC make = 0x01 */
        if (sc == 0x01) {
            write(1, "uterm: quit\n", 12);
            exit(0);
        }
        /* Enter */
        if (sc == 0x1C) {
            line[line_len] = 0;
            int want_exit = (line_len == 4 &&
                line[0]=='e' && line[1]=='x' && line[2]=='i' && line[3]=='t');
            handle_line();
            line_len = 0;
            if (want_exit) {
                draw_ui(ww, hh);
                exit(0);
            }
            draw_prompt_row();
            draw_ui(ww, hh);
            continue;
        }
        /* Backspace */
        if (sc == 0x0E) {
            if (line_len > 0) {
                line_len--;
                line[line_len] = 0;
            }
            draw_prompt_row();
            draw_ui(ww, hh);
            continue;
        }
        /* ignore break codes (high bit) */
        if (sc & 0x80)
            continue;

        char ch = scancode_ascii(sc);
        if (ch && line_len < MAX_LINE) {
            line[line_len++] = ch;
            line[line_len] = 0;
            draw_prompt_row();
            draw_ui(ww, hh);
        }
        yield();
    }
}
