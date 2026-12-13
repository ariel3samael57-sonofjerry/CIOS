#include <stdbool.h>

bool host_syntax_valid(const char *s) {
    int d = 0;
    for (; *s; ++s) {
        if (*s == '{') ++d;
        else if (*s == '}') { if (--d < 0) return false; }
    }
    return d == 0;
}
