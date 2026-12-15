#include <stdbool.h>

bool seal_pkg_decl_syntax(const char *s) {
    return s && s[0] == 'p' && s[1] == 'k' && s[2] == 'g';
}

int main(void) {
    return seal_pkg_decl_syntax("pkg foo;") ? 0 : 1;
}
