void unused_import_pass(const char *src) {
    (void)src;
    /* detect unused imports */
}
#include "analysis.h"

int unused_import_pass(const char *src) {
    (void)src;
    return 0;
}
