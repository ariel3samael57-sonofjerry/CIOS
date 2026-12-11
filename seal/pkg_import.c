#include <stddef.h>

int seal_resolve_import(const char *pkg) {
    if (!pkg) return -1;
    if (pkg[0]=='s' && pkg[1]=='t' && pkg[2]=='d' && pkg[3]==0) return 1;
    if (pkg[0]=='s' && pkg[1]=='e' && pkg[2]=='a' && pkg[3]=='l' && pkg[4]==0) return 2;
    return 0;
}
