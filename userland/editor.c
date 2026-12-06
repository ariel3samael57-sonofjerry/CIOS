#include "gui.h"
#include "buffer.h"

static void render_line(Window *w, const char *line, int y, int curx) {
  draw_text(w, 0, y, line);
  if (y == w->cursor_y) draw_cursor(w, curx, y);
}

void editor_render(Window *w, Buffer *buf) {
  for (int i = 0; i < buf->line_count && i < w->height; i++)
    render_line(w, buf->lines[i], i, buf->cursor_x);
}

void editor_edit(Buffer *buf, Key k) {
  if (k == KEY_BACKSPACE) buf_delete(buf);
  else if (k == KEY_ENTER) buf_insert_line(buf);
  else if (k == KEY_LEFT) buf->cursor_x--;
  else if (k == KEY_RIGHT) buf->cursor_x++;
  else if (k >= 32 && k < 127) buf_insert_char(buf, k);
}

void editor_save(Buffer *buf) { buffer_save(buf); }

void app_register(void) {
  register_app("editor", editor_render, editor_edit, editor_save);
}

int editor_run(void) {
	gui_open();
	gui_edit();
	gui_save();
	return 0;
}
