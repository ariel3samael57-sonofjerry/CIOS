#include "seal.h"
#include <assert.h>

static int logged = 0;
static void hook(const char *msg) { logged = 1; }

int main(void) {
    seal_set_log_hook(hook);
    seal_log("test");
    assert(logged == 1);
    return 0;
}
