#include "include/a11y.h"
#include "include/kernel.h"
#include "include/journal.h"

static int enabled;

void a11y_init(void) { enabled = 0; }
void a11y_set(int on) {
    enabled = on ? 1 : 0;
    journal_log(0, enabled ? "a11y on" : "a11y off");
}
int a11y_enabled(void) { return enabled; }

uint32_t a11y_bg(void)     { return enabled ? 0x000000u : 0x1A1B26u; }
uint32_t a11y_text(void)   { return enabled ? 0xFFFFFFu : 0xC0CAF5u; }
uint32_t a11y_accent(void) { return enabled ? 0xFFFF00u : 0x9ECE6Au; }
uint32_t a11y_title(void)  { return enabled ? 0x00FFFFu : 0x7AA2F7u; }
uint32_t a11y_warn(void)   { return enabled ? 0xFF8800u : 0xE0AF68u; }

void a11y_report(void) {
    console_write("a11y: ");
    console_write(enabled ? "high-contrast ON" : "default palette");
    console_write("\n");
}
