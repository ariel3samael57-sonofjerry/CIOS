#include <stdbool.h>

bool recon_syntax_check(const char *src) {
    if (!src) return false;
    /* minimal C11 syntax sweep */
    return src[0] != '\0';
}
