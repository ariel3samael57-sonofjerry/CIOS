#include <stdbool.h>

bool seal_journal_hook_test(void) {
    /* minimal harness: call hook and verify no crash */
    extern void seal_journal_hook(void);
    seal_journal_hook();
    return true;
}

int main(void) {
    return seal_journal_hook_test() ? 0 : 1;
}
/* SEAL journal hook unit test skeleton */
/* freestanding C11, no libc */

#include <stdint.h>
#include <stddef.h>

/* Mock SEAL journal hook interface */
typedef struct seal_journal_hook {
    void (*on_entry)(const char *event, uint64_t timestamp);
    void (*on_exit)(const char *event, uint64_t timestamp, int status);
} seal_journal_hook_t;

static int g_test_passed = 0;
static int g_test_failed = 0;

static void test_assert(int cond, const char *msg) {
    if (cond) {
        g_test_passed++;
    } else {
        g_test_failed++;
    }
}

static void mock_on_entry(const char *event, uint64_t timestamp) {
    (void)event;
    (void)timestamp;
}

static void mock_on_exit(const char *event, uint64_t timestamp, int status) {
    (void)event;
    (void)timestamp;
    (void)status;
}

void test_seal_journal_hook_basic(void) {
    seal_journal_hook_t hook = {
        .on_entry = mock_on_entry,
        .on_exit = mock_on_exit
    };

    test_assert(hook.on_entry != 0, "on_entry registered");
    test_assert(hook.on_exit != 0, "on_exit registered");

    hook.on_entry("test_event", 12345);
    hook.on_exit("test_event", 12345, 0);
    test_assert(1, "hook callbacks execute");
}

void test_seal_journal_hook_null_safety(void) {
    seal_journal_hook_t hook = {0};
    test_assert(hook.on_entry == 0, "null on_entry");
    test_assert(hook.on_exit == 0, "null on_exit");
}

int main(void) {
    test_seal_journal_hook_basic();
    test_seal_journal_hook_null_safety();
    return g_test_failed ? 1 : 0;
}
