#include "gui.h"

int editor_run(void) {
	gui_open();
	gui_edit();
	gui_save();
	return 0;
}
