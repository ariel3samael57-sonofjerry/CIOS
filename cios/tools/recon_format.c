/* Freestanding Recon formatter (C11, no libc) */

typedef unsigned long size_t;

int recon_format_entry(char *buf, size_t cap, const char *key, const char *val) {
    size_t i = 0;

    if (!buf || cap == 0 || !key || !val) {
        return -1;
    }

    while (*key && i + 1 < cap) {
        buf[i++] = *key++;
    }

    if (i + 2 >= cap) {
        return -1;
    }
    buf[i++] = ':';
    buf[i++] = ' ';

    while (*val && i + 1 < cap) {
        buf[i++] = *val++;
    }

    if (i + 1 >= cap) {
        return -1;
    }
    buf[i++] = '\n';

    if (i >= cap) {
        return -1;
    }
    buf[i] = '\0';

    return (int)i;
}

