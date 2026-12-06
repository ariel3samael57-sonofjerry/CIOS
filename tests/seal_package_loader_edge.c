#include <stddef.h>
int seal_pkg_load(const void*, size_t);
int main(void) {
    if (seal_pkg_load(NULL, 0) != 0) return 1;
    if (seal_pkg_load((void*)1, 0) != 0) return 2;
    if (seal_pkg_load(NULL, 64) != 0) return 3;
    return 0;
}
