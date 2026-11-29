#pragma once
#include <stdint.h>

/* Phase U — display server ownership */
enum display_owner {
    DISP_NONE = 0,
    DISP_KERNEL = 1,
    DISP_USER = 2
};

void display_init(void);
int  display_claim(int mode);      /* mode: DISP_KERNEL or DISP_USER; 0 ok */
void display_release(void);
int  display_owner(void);          /* enum display_owner */
/* M11 #227: 1 while a userspace compositor owns the display. While
   set, the kernel desktop must not paint: the compositor owns the
   framebuffer. */
int  display_compositor_active(void);
int  display_owner_pid(void);
/* 1 if current context may draw to FB */
int  display_may_draw(void);
void display_report(void);
