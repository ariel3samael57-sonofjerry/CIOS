#pragma once
#include <stdint.h>

void ps2_init(void);
int  ps2_poll_key(void);

struct ps2_mouse {
    int x, y;
    int buttons; /* bit0=left bit1=right bit2=middle */
    int present;
};

void ps2_mouse_poll(struct ps2_mouse *out);
int  ps2_mouse_present(void);
void ps2_set_screen(int w, int h);
