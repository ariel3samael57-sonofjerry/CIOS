#include <stddef.h>

void seal_csv_write(char *buf, size_t cap, const char *hdr, const char *row) {
    size_t i = 0;
    while (hdr && i < cap - 1) buf[i++] = *hdr++;
    if (i < cap - 1) buf[i++] = '\n';
    while (row && i < cap - 1) buf[i++] = *row++;
    buf[i] = '\0';
}
