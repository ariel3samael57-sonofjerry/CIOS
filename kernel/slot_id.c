#include "include/kernel.h"

#ifndef CIOS_BUILD_SLOT
#define CIOS_BUILD_SLOT '?'
#endif

char aios_build_slot(void) {
    return (char)CIOS_BUILD_SLOT;
}

const char *aios_build_slot_name(void) {
    static char buf[2];
    char s = aios_build_slot();
    if (s == 'A' || s == 'B') {
        buf[0] = s;
        buf[1] = 0;
        return buf;
    }
    return "default";
}
