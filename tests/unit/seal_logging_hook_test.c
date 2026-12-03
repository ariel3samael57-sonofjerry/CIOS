#include <stdio.h>
#include <string.h>
#include <assert.h>

typedef struct {
    int called;
    char last_msg[256];
} JournalStub;

static JournalStub g_stub;

void seal_journal_write(const char *msg) {
    g_stub.called = 1;
    strncpy(g_stub.last_msg, msg, sizeof(g_stub.last_msg) - 1);
    g_stub.last_msg[sizeof(g_stub.last_msg) - 1] = '\0';
}

void seal_log_info(const char *fmt, ...) {
    char buf[256];
    va_list args;
    va_start(args, fmt);
    vsnprintf(buf, sizeof(buf), fmt, args);
    va_end(args);
    seal_journal_write(buf);
}

int main(void) {
    g_stub.called = 0;
    memset(g_stub.last_msg, 0, sizeof(g_stub.last_msg));

    seal_log_info("test message %d", 42);

    assert(g_stub.called == 1);
    assert(strcmp(g_stub.last_msg, "test message 42") == 0);

    g_stub.called = 0;
    seal_log_info("another %s", "msg");
    assert(g_stub.called == 1);
    assert(strcmp(g_stub.last_msg, "another msg") == 0);

    return 0;
}
