#include <stdarg.h>
static void log_hook(const char *fmt, ...) { va_list ap; va_start(ap, fmt); va_end(ap); }
int main(void) { log_hook("test"); return 0; }
