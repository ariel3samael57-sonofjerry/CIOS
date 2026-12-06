#include <stdio.h>
#include <string.h>
#include "a11y.h"

static int gui_enabled = 1;

void settings_load(void) {
    FILE *f = fopen("settings.cfg", "r");
    if (f) {
        fscanf(f, "%d", &gui_enabled);
        fclose(f);
    }
}

void settings_save(void) {
    FILE *f = fopen("settings.cfg", "w");
    if (f) {
        fprintf(f, "%d\n", gui_enabled);
        fclose(f);
    }
}

void settings_gui_toggle(int on) {
    gui_enabled = on;
    settings_save();
}

void settings_net_status(const char *link, const char *ip) {
    printf("net: %s %s\n", link, ip);
}

int settings_main(void) { a11y_palette_switch(); return 0; }
