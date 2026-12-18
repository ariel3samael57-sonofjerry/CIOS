#include <stdarg.h>
#include <stddef.h>

int seal_vsnprintf(char *buf, size_t len, const char *fmt, va_list ap) {
    size_t i = 0;
    for (; *fmt && i + 1 < len; ++fmt) {
        if (*fmt == '%' && *++fmt == 's') {
            const char *s = va_arg(ap, const char *);
            while (*s && i + 1 < len) buf[i++] = *s++;
        } else {
            buf[i++] = *fmt;
        }
    }
    if (len) buf[i] = '\0';
    return (int)i;
}
