#include <stddef.h>

int parse_netlist(const char *src, size_t n) {
    int gates = 0;
    for (size_t i = 0; i < n; i++) {
        if (src[i] == '(') gates++;
        if (src[i] == ')') gates--;
        if (gates < 0) return -1;
    }
    return gates == 0 ? 0 : -1;
}
