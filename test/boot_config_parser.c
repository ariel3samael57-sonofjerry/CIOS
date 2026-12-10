#include <stddef.h>

int boot_config_parse(const char *s, size_t len, int *out) {
    if (!s || !out || len == 0) return 0;
    int v = 0;
    for (size_t i = 0; i < len; i++) {
        if (s[i] >= '0' && s[i] <= '9') v = v * 10 + (s[i] - '0');
        else return 0;
    }
    *out = v;
    return 1;
}
