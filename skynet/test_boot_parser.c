#include <stdio.h>
#include <string.h>
#include <assert.h>

typedef struct {
    char name[16];
    int value;
} boot_param_t;

int parse_boot(const char *input, boot_param_t *out, int max_params) {
    if (!input || !out || max_params <= 0) return -1;

    int count = 0;
    const char *p = input;

    while (*p && count < max_params) {
        while (*p == ' ') p++;
        if (!*p) break;

        char *end_name;
        const char *eq = strchr(p, '=');
        if (!eq) return -1;

        size_t name_len = (size_t)(eq - p);
        if (name_len >= sizeof(out[count].name)) return -1;

        memcpy(out[count].name, p, name_len);
        out[count].name[name_len] = '\0';

        const char *val_start = eq + 1;
        out[count].value = 0;
        while (*val_start) {
            if (*val_start < '0' || *val_start > '9') return -1;
            out[count].value = out[count].value * 10 + (*val_start - '0');
            val_start++;
        }

        p = val_start;
        count++;
    }

    return count;
}

int main(void) {
    boot_param_t params[4];
    int n = parse_boot("a=1 b=2 c=3", params, 4);
    assert(n == 3);
    assert(params[0].value == 1);
    assert(params[1].value == 2);
    assert(params[2].value == 3);
    return 0;
}
