#include <stdbool.h>
static bool check_numeric(const char *lit) {
    if (!lit) return false;
    for (int i=0; lit[i]; i++) if (lit[i]<'0'||lit[i]>'9') return false;
    return true;
}
int main(void) {
    if (!check_numeric("123")) return 1;
    if (check_numeric("12a")) return 1;
    return 0;
}
