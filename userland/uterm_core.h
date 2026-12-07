/* uterm_core scroll/view */
static size_t view_off;
void ut_view_up(size_t n) { if (view_off) view_off -= n; }
void ut_view_down(size_t n) { view_off += n; }
void ut_view_page_up(void) { ut_view_up(24); }
void ut_view_page_down(void) { ut_view_down(24); }
/* uterm_core.h: pure terminal model for userland/uterm.c (job #2489).
 * No syscalls and no libc, so the same code runs in ring 3 and in the host
 * test (tests/uterm-core.sh).
 *
 *  - logical lines live in a ring (scroll = advance head, O(1))
 *  - cols/rows come from the window layout, not fixed constants
 *  - wrapping happens at render time, so a resize reflows for free
 *  - ut_render() builds a frame, and the caller repaints only the rows that
 *    differ from the previous frame (dirty-row repaint)
 *  - set-1 scancodes with Shift/Caps and 0xE0 prefix handling */
#ifndef UTERM_CORE_H
#define UTERM_CORE_H

#define UT_GLYPH_W     8
#define UT_GLYPH_H     14
#define UT_MAX_COLS    160
#define UT_MAX_ROWS    64
#define UT_HIST        128           /* logical lines kept */
#define UT_LINE_MAX    159           /* chars per logical line */
#define UT_BLINK_TICKS 50            /* PIT runs at 100 Hz -> 0.5 s phase */

struct ut_rect { int x, y, w, h; };

struct ut_layout {
    struct ut_rect win;              /* window frame */
    struct ut_rect text;             /* text area inside the frame */
    int cols, rows;
};

struct ut_term {
    char lines[UT_HIST][UT_LINE_MAX + 1];
    int head;                        /* oldest logical line */
    int count;                       /* logical lines stored */
    int cols, rows;
    int shift, caps, e0;
};

enum { UT_K_NONE = 0, UT_K_CHAR, UT_K_ENTER, UT_K_BS, UT_K_ESC };

/* Same frame rules as the old draw_ui(): 40 px margin, 400x280 minimum,
 * 24 px title bar, 12 px text inset. */
static inline struct ut_layout ut_compute_layout(int ww, int hh) {
    struct ut_layout l;
    l.win.x = 40;
    l.win.y = 40;
    l.win.w = ww - 80 < 400 ? 400 : ww - 80;
    l.win.h = hh - 80 < 280 ? 280 : hh - 80;
    l.text.x = l.win.x + 12;
    l.text.y = l.win.y + 36;
    l.text.w = l.win.w - 24;
    l.text.h = l.win.h - 48;
    l.cols = l.text.w / UT_GLYPH_W;
    l.rows = l.text.h / UT_GLYPH_H;
    if (l.cols > UT_MAX_COLS) l.cols = UT_MAX_COLS;
    if (l.rows > UT_MAX_ROWS) l.rows = UT_MAX_ROWS;
    if (l.cols < 1) l.cols = 1;
    if (l.rows < 2) l.rows = 2;
    return l;
}

static inline void ut_init(struct ut_term *t, int cols, int rows) {
    t->head = 0;
    t->count = 0;
    t->cols = cols;
    t->rows = rows;
    t->shift = t->caps = t->e0 = 0;
}

static inline void ut_resize(struct ut_term *t, int cols, int rows) {
    t->cols = cols < 1 ? 1 : (cols > UT_MAX_COLS ? UT_MAX_COLS : cols);
    t->rows = rows < 2 ? 2 : (rows > UT_MAX_ROWS ? UT_MAX_ROWS : rows);
}

static inline void ut_clear(struct ut_term *t) {
    t->head = 0;
    t->count = 0;
}

static inline const char *ut_line(const struct ut_term *t, int i) {
    return t->lines[(t->head + i) % UT_HIST];
}

static inline void ut_push(struct ut_term *t, const char *s) {
    int slot;
    if (t->count < UT_HIST) {
        slot = (t->head + t->count) % UT_HIST;
        t->count++;
    } else {
        slot = t->head;                      /* overwrite the oldest */
        t->head = (t->head + 1) % UT_HIST;
    }
    int n = 0;
    while (s && s[n] && n < UT_LINE_MAX) {
        t->lines[slot][n] = s[n];
        n++;
    }
    t->lines[slot][n] = 0;
}

static inline int ut_strlen(const char *s) {
    int n = 0;
    while (s[n]) n++;
    return n;
}

/* Number of visual rows a logical line takes at `cols` (empty line = 1). */
static inline int ut_visual_rows(const char *s, int cols) {
    int n = ut_strlen(s);
    return n == 0 ? 1 : (n + cols - 1) / cols;
}

/* Fill frame[rows][cols+1] (NUL-terminated, space-padded). The last row is
 * the prompt: "$ " + input + cursor (when cursor_on), showing the tail if it
 * does not fit. The rows above it hold the newest wrapped output lines. */
static inline void ut_render(const struct ut_term *t, const char *input,
                             int cursor_on, char frame[][UT_MAX_COLS + 1]) {
    int cols = t->cols, rows = t->rows;
    for (int r = 0; r < rows; r++) {
        for (int c = 0; c < cols; c++) frame[r][c] = ' ';
        frame[r][cols] = 0;
    }
    /* output area: rows-1 visual rows, bottom-aligned, newest last */
    int out_rows = rows - 1;
    int r = out_rows - 1;
    for (int i = t->count - 1; i >= 0 && r >= 0; i--) {
        const char *s = ut_line(t, i);
        int n = ut_strlen(s);
        int vr = ut_visual_rows(s, cols);
        for (int v = vr - 1; v >= 0 && r >= 0; v--, r--) {
            int off = v * cols;
            for (int c = 0; c < cols && off + c < n; c++)
                frame[r][c] = s[off + c];
        }
    }
    /* prompt row */
    char p[UT_LINE_MAX + 4];
    int pn = 0;
    p[pn++] = '$';
    p[pn++] = ' ';
    for (int i = 0; input && input[i] && pn < UT_LINE_MAX + 1; i++)
        p[pn++] = input[i];
    p[pn++] = cursor_on ? '_' : ' ';
    int start = pn > cols ? pn - cols : 0;
    for (int c = 0; start + c < pn && c < cols; c++)
        frame[rows - 1][c] = p[start + c];
}

/* Blink phase from PIT ticks: 1 = cursor shown. */
static inline int ut_blink_on(long ticks) {
    return ((ticks / UT_BLINK_TICKS) & 1) == 0;
}

/* Set-1 scancode -> key event. Tracks Shift (0x2A/0x36), Caps (0x3A) and the
 * 0xE0 extended prefix (extended keys are swallowed in slice A). */
static inline int ut_key(struct ut_term *t, long sc, char *out) {
    static const char lo[0x3A + 1] =
        "\0\0" "1234567890-=" "\0\0" "qwertyuiop[]" "\0\0" "asdfghjkl;'`"
        "\0" "\\zxcvbnm,./" "\0*\0 ";
    static const char hi[0x3A + 1] =
        "\0\0" "!@#$%^&*()_+" "\0\0" "QWERTYUIOP{}" "\0\0" "ASDFGHJKL:\"~"
        "\0" "|ZXCVBNM<>?" "\0*\0 ";
    *out = 0;
    if (sc < 0) return UT_K_NONE;
    if (sc == 0xE0) { t->e0 = 1; return UT_K_NONE; }
    if (t->e0) { t->e0 = 0; return UT_K_NONE; }
    if (sc == 0x2A || sc == 0x36) { t->shift = 1; return UT_K_NONE; }
    if (sc == 0xAA || sc == 0xB6) { t->shift = 0; return UT_K_NONE; }
    if (sc == 0x3A) { t->caps = !t->caps; return UT_K_NONE; }
    if (sc & 0x80) return UT_K_NONE;          /* other break codes */
    if (sc == 0x01) return UT_K_ESC;
    if (sc == 0x1C) return UT_K_ENTER;
    if (sc == 0x0E) return UT_K_BS;
    if (sc >= 0x3A) return UT_K_NONE;
    char c = t->shift ? hi[sc] : lo[sc];
    if (!c || c == '*') return UT_K_NONE;      /* keypad '*' slot unused */
    if (t->caps && c >= 'a' && c <= 'z') c = (char)(c - 'a' + 'A');
    else if (t->caps && t->shift && c >= 'A' && c <= 'Z') c = (char)(c - 'A' + 'a');
    *out = c;
    return UT_K_CHAR;
}

#endif
