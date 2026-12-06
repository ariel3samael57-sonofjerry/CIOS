/* Host test for userland/uterm_core.h (job #2489). */
#include <stdio.h>
#include <string.h>
#include "../userland/uterm_core.h"

static int fails;
#define CHECK(c, ...) do { if (!(c)) { fprintf(stderr, "FAIL %s:%d: ", __FILE__, __LINE__); \
    fprintf(stderr, __VA_ARGS__); fputc('\n', stderr); fails++; } } while (0)

static struct ut_term t;
static char fr[UT_MAX_ROWS][UT_MAX_COLS + 1];

static int rtrim_eq(const char *row, const char *want) {
    size_t n = strlen(want);
    if (strncmp(row, want, n) != 0) return 0;
    for (const char *p = row + n; *p; p++) if (*p != ' ') return 0;
    return 1;
}

static char key(long sc) { char c; return ut_key(&t, sc, &c) == UT_K_CHAR ? c : 0; }

int main(void) {
    /* layout: same frame rules as the old draw_ui */
    struct ut_layout l = ut_compute_layout(640, 480);
    CHECK(l.win.w == 560 && l.win.h == 400, "win %dx%d", l.win.w, l.win.h);
    CHECK(l.cols == 67 && l.rows == 25, "640x480 -> %dx%d", l.cols, l.rows);
    l = ut_compute_layout(320, 200);                 /* clamps to 400x280 */
    CHECK(l.cols == (400 - 24) / 8 && l.rows == (280 - 48) / 14, "min %dx%d", l.cols, l.rows);
    l = ut_compute_layout(4096, 2160);
    CHECK(l.cols == UT_MAX_COLS && l.rows == UT_MAX_ROWS, "max clamp %dx%d", l.cols, l.rows);

    /* ring scroll: rows+3 lines keep the newest rows-1 above the prompt */
    ut_init(&t, 20, 5);
    char b[32];
    for (int i = 0; i < 5 + 3; i++) { snprintf(b, sizeof b, "line %d", i); ut_push(&t, b); }
    ut_render(&t, "ls", 1, fr);
    CHECK(rtrim_eq(fr[0], "line 4") && rtrim_eq(fr[3], "line 7"), "scroll: '%s' .. '%s'", fr[0], fr[3]);
    CHECK(rtrim_eq(fr[4], "$ ls_"), "prompt '%s'", fr[4]);
    ut_render(&t, "ls", 0, fr);
    CHECK(rtrim_eq(fr[4], "$ ls"), "blink off '%s'", fr[4]);

    /* history ring overflow keeps the newest UT_HIST lines */
    ut_init(&t, 20, 5);
    for (int i = 0; i < UT_HIST + 10; i++) { snprintf(b, sizeof b, "h%d", i); ut_push(&t, b); }
    CHECK(t.count == UT_HIST && strcmp(ut_line(&t, 0), "h10") == 0, "oldest '%s'", ut_line(&t, 0));
    CHECK(strcmp(ut_line(&t, UT_HIST - 1), "h137") == 0, "newest '%s'", ut_line(&t, UT_HIST - 1));

    /* reflow: a 70-char line is 2 rows at 60 cols, 1 row at 80 */
    char seventy[71];
    for (int i = 0; i < 70; i++) seventy[i] = (char)('a' + i % 26);
    seventy[70] = 0;
    ut_init(&t, 60, 6);
    ut_push(&t, seventy);
    CHECK(ut_visual_rows(seventy, 60) == 2 && ut_visual_rows(seventy, 80) == 1, "visual rows");
    ut_render(&t, "", 1, fr);
    CHECK(strncmp(fr[3], seventy, 60) == 0 && strncmp(fr[4], seventy + 60, 10) == 0, "wrap at 60");
    ut_resize(&t, 80, 6);
    ut_render(&t, "", 1, fr);
    CHECK(strncmp(fr[4], seventy, 70) == 0 && rtrim_eq(fr[3], ""), "unwrap at 80");

    /* long input: prompt shows the tail */
    ut_init(&t, 10, 3);
    ut_render(&t, "abcdefghijklmnop", 1, fr);
    CHECK(strcmp(fr[2], "hijklmnop_") == 0, "tail '%s'", fr[2]);

    /* keys: plain, shift, caps, caps+shift, extended prefix swallowed */
    ut_init(&t, 10, 3);
    CHECK(key(0x02) == '1' && key(0x10) == 'q' && key(0x39) == ' ' && key(0x2B) == '\\', "plain");
    ut_key(&t, 0x2A, b);
    CHECK(key(0x02) == '!' && key(0x10) == 'Q' && key(0x28) == '"' && key(0x35) == '?', "shift");
    ut_key(&t, 0xAA, b);
    CHECK(key(0x02) == '1', "shift released");
    ut_key(&t, 0x3A, b);
    CHECK(key(0x10) == 'Q' && key(0x02) == '1', "caps");
    ut_key(&t, 0x36, b);
    CHECK(key(0x10) == 'q', "caps+shift");
    ut_key(&t, 0xB6, b);
    ut_key(&t, 0x3A, b);
    CHECK(key(0x10) == 'q', "caps off");
    char c;
    CHECK(ut_key(&t, 0xE0, &c) == UT_K_NONE && ut_key(&t, 0x48, &c) == UT_K_NONE, "E0 arrow swallowed");
    CHECK(ut_key(&t, 0x1C, &c) == UT_K_ENTER && ut_key(&t, 0x0E, &c) == UT_K_BS &&
          ut_key(&t, 0x01, &c) == UT_K_ESC && ut_key(&t, 0x9C, &c) == UT_K_NONE, "specials");

    /* blink: 50-tick phases at 100 Hz */
    CHECK(ut_blink_on(0) && ut_blink_on(49) && !ut_blink_on(50) && ut_blink_on(100), "blink");

    if (fails) { fprintf(stderr, "%d failure(s)\n", fails); return 1; }
    puts("uterm core: ok");
    return 0;
}
