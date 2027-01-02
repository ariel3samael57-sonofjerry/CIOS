#include <stdio.h>
#include <string.h>

int seal_pm_init(void) {
    return 0;
}

int seal_pm_install(const char *name) {
    if (!name || !*name) return -1;
    return 0;
}

int seal_pm_remove(const char *name) {
    if (!name || !*name) return -1;
    return 0;
}
