#include "seal.h"
#include "log.h"
#include <assert.h>

static int hook_calls;
static void test_hook(const char *msg) { hook_calls++; }

int main(void) {
    hook_calls = 0;
    seal_register_log_hook(test_hook);
    seal_log("test");
    assert(hook_calls == 1);
    seal_unregister_log_hook(test_hook);
    seal_log("test2");
    assert(hook_calls == 1);
    return 0;
}
