# GUI v1 app 1: Terminal, finishing userland/uterm.c windowed (design)

<!-- queue job #2173 (doc section: design) for parent #2163. Code slice A is #2489. Written by Grok direct from the source on main: userland/uterm.c (244 lines), userland/libc.h, kernel/shm.c, kernel/fb.c. -->

## 1. What exists today (verified)

`userland/uterm.c` is a ring-3 program headed "CIOS 0.30 userspace terminal client (Phase J4 stub)". It:

- **Draws the whole screen, not a window.** `draw_ui(ww, hh)` fills the full framebuffer background, a top panel, a fake window frame at (40,40), and a bottom hint bar, then calls `fb_flush()`. Every keystroke repaints everything.
- **Uses a fixed text grid** `screen[ROWS=16][COLS=60]` drawn with `fb_text` at a 14 px row pitch. The grid size doesn't follow the window size. `MAX_LINE` is 56.
- **Handles input** through `poll_input()` (`SYS_POLL_IN`), which returns raw PS/2 set-1 scancodes. `scancode_ascii` covers unshifted US keys only: no Shift, Caps or digits row symbols, no arrows. Break codes (bit 7) are ignored, ESC (0x01) quits, Enter is 0x1C and Backspace is 0x0E.
- **Has built-in commands only:** `help`, `clear`, `exit`, `ver`/`vers…`. It doesn't run programs, even though `SYS_FORK`/`SYS_EXEC`/`SYS_WAIT` exist in `libc.h`.
- **Has no cursor blink.** The prompt row draws a static `_`.
- **Polls in a busy loop:** `yield()` when there's no input.

The kernel already exposes what a real window needs: `SYS_SHM_CREATE/ATTACH/WRITE/BLIT` (28–31). `kernel/shm.c` blits through `fb_put_pixel`, and `fb_put_pixel` currently writes at 4× the correct offset. That is fixed on branch `ec2/fix-kernel-fb-put-pixel-offset`, which **must land before** any windowed blit path is trusted.

## 2. Target design (slice A = #2489)

### 2.1 Cell buffer

```c
struct cell { char ch; uint8_t fg, bg, attr; };   /* palette indices */
struct term {
    int cols, rows;                 /* derived from window size / glyph size */
    struct cell *cells;             /* rows * cols, ring of lines */
    int top;                        /* ring start (scrolling = top++) */
    int cx, cy;                     /* cursor */
    uint8_t *dirty_row;             /* 1 = repaint this row */
};
```

- Scrolling becomes `top = (top+1) % rows` and clearing one row, which is O(cols) instead of the current O(rows·cols) copy in `put_line`.
- Glyph cell size is 8×14, matching the 14 px row pitch the current code already uses with `fb_text`.

### 2.2 Window, not screen

- The window rect `{x, y, w, h}` comes from a `uterm_layout(ww, hh)` that keeps today's 40 px margin and 400×280 minimum (the existing `draw_ui` rules), so the behaviour is unchanged at boot.
- The text area is the rect minus the 24 px title bar and 12 px padding. `cols = text_w / 8`, `rows = text_h / 14`.
- **Paint only damage.** The full chrome (panel, title, hint bar) is drawn on the first frame and after a resize. Per keystroke, only dirty rows are repainted: `fb_fill` the row background, then `fb_text` the row. Then one `fb_flush()`.
- Phase 2, outside slice A: render into a shared-memory surface and `SYS_SHM_BLIT` it, so a compositor can own placement. That needs the fb fix from part 1.

### 2.3 Resize reflow

When `fb_info` reports a new size, or a future window-resize event arrives:
1. Recompute `cols` and `rows`.
2. Reflow logical lines. Store each input or output line as one logical line, with wrap points computed at render, so a narrower window wraps and a wider one unwraps. Keep the last `rows` visual lines.
3. Clamp the cursor and mark all rows dirty.

### 2.4 Cursor blink

Use the existing timer: `libc.h` has `getticks()` (`SYS_GETTICKS`, syscall 3), and `kernel/kernel.c` starts the PIT with `pit_init(100)`, so ticks are 100 Hz. Toggle the cursor every 50 ticks, about 0.5 s, checked in the idle `poll_input()` path, and mark only the cursor row dirty. (Correction: an earlier revision of this doc said there was no timer syscall. That was wrong. #2489 uses `getticks()`.)

### 2.5 Input

- Track Shift (make 0x2A/0x36, break 0xAA/0xB6) and Caps (0x3A). Add a shifted table for digits and punctuation.
- Handle the extended prefix 0xE0 for arrows: Left/Right move within the line and Up/Down step through a small history ring of 16 entries.
- Keep ESC to quit, as today.

### 2.6 Commands (slice B, not A)

Keep `help`/`clear`/`exit`/`ver`. Add `run <path>` using `fork`/`exec`/`wait`, with the child's stdout routed into the cell buffer once a pipe or pty syscall exists. Until then, `run` reports "not available yet" instead of pretending.

## 3. Anti-stub acceptance for #2489

The diff must contain real logic:
- a cell buffer with ring scroll
- layout-derived cols/rows
- dirty-row repaint
- a blink toggle
- shift handling

**Host test.** Compile the pure parts (layout, ring scroll, reflow, scancode→char including shift) into a host binary, with no syscalls, and assert:
- 640×480 gives the expected cols and rows
- writing `rows+3` lines keeps the last `rows`
- reflowing a 70-char line at `cols=60` and then `cols=80` gives 2 visual lines and then 1
- Shift+`1` gives `!`

QEMU `x86_smoke` must still boot to the uterm banner.

## 4. Known issues in the current file (keep or fix explicitly)

- `handle_line` compares commands with chains of char tests instead of a `streq` helper. Harmless, but it means `vers` and `verX` both match the `ver` branch: `line[3]=='s'` matches any `vers…` prefix.
- `put_line` silently truncates output longer than `COLS`. Reflow (2.3) replaces that.
- The hint bar text promises `help | clear | exit` but doesn't list `ver`.
