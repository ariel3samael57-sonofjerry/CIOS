#include <stdint.h>

typedef struct {
    uint8_t data[64];
    uint8_t len;
} nl_token;

int nl_tokenize(const char *s, nl_token *out) {
    uint8_t i = 0;
    while (*s && i < 64) {
        if (*s == ' ' || *s == '\n' || *s == '\t') {
            s++;
            continue;
        }
        out[i].len = 0;
        while (*s && *s != ' ' && *s != '\n' && *s != '\t') {
            if (out[i].len < 64) {
                out[i].data[out[i].len++] = (uint8_t)*s;
            }
            s++;
        }
        i++;
    }
    return (int)i;
}
