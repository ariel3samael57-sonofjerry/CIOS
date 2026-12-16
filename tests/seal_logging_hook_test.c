#include <stdbool.h>
static bool logged = false;
void seal_log_hook(const char *msg) { logged = true; }
int main(void) {
    seal_log_hook("test");
    return logged ? 0 : 1;
}
