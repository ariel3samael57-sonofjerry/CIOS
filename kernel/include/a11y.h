#pragma once
#include <stdint.h>

void a11y_init(void);
void a11y_set(int on);
int  a11y_enabled(void);
uint32_t a11y_bg(void);
uint32_t a11y_text(void);
uint32_t a11y_accent(void);
uint32_t a11y_title(void);
uint32_t a11y_warn(void);
void a11y_report(void);
