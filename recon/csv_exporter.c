#include <stddef.h>
void write_csv_line(char *buf, size_t len, const char *exp, const char *res) {
    size_t i = 0;
    while (*exp && i < len-1) buf[i++] = *exp++;
    if (i < len-1) buf[i++] = ',';
    while (*res && i < len-1) buf[i++] = *res++;
    if (i < len) buf[i] = '\0';
}
