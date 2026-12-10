#include <stdint.h>

extern void *skynet_syscall_table[];

int test_skynet_syscall_table(void) {
    if (skynet_syscall_table[0] == 0) return 1;
    return 0;
}
/* SPDX-License-Identifier: MIT */
/* Host-runnable unit tests for Skynet kernel syscall stubs */
#include <stdint.h>
#include <stddef.h>
#include <assert.h>
#include <stdio.h>
#include <string.h>

/* Syscall numbers matching kernel ABI */
enum {
    SYS_READ    = 0,
    SYS_WRITE   = 1,
    SYS_OPEN    = 2,
    SYS_CLOSE   = 3,
    SYS_EXIT    = 4,
    SYS_YIELD   = 5,
    SYS_GETPID  = 6,
    SYS_NANOSLEEP = 7,
};

/* Host-side syscall stub implementations for testing */
static int64_t host_sys_read(int fd, void *buf, size_t count) {
    (void)fd; (void)buf; (void)count;
    return -1; /* ENOSYS in test harness */
}

static int64_t host_sys_write(int fd, const void *buf, size_t count) {
    (void)fd; (void)buf; (void)count;
    return -1;
}

static int64_t host_sys_open(const char *path, int flags, int mode) {
    (void)path; (void)flags; (void)mode;
    return -1;
}

static int64_t host_sys_close(int fd) {
    (void)fd;
    return -1;
}

static void host_sys_exit(int code) {
    (void)code;
    /* In host test, we don't actually exit */
}

static int64_t host_sys_yield(void) {
    return 0;
}

static int64_t host_sys_getpid(void) {
    return 42; /* Fixed test PID */
}

static int64_t host_sys_nanosleep(const struct timespec *req, struct timespec *rem) {
    (void)req; (void)rem;
    return 0;
}

/* Syscall dispatch table for host testing */
typedef int64_t (*syscall_fn_t)(uint64_t, uint64_t, uint64_t, uint64_t, uint64_t, uint64_t);

static syscall_fn_t syscall_table[] = {
    [SYS_READ]      = (syscall_fn_t)host_sys_read,
    [SYS_WRITE]     = (syscall_fn_t)host_sys_write,
    [SYS_OPEN]      = (syscall_fn_t)host_sys_open,
    [SYS_CLOSE]     = (syscall_fn_t)host_sys_close,
    [SYS_EXIT]      = (syscall_fn_t)host_sys_exit,
    [SYS_YIELD]     = (syscall_fn_t)host_sys_yield,
    [SYS_GETPID]    = (syscall_fn_t)host_sys_getpid,
    [SYS_NANOSLEEP] = (syscall_fn_t)host_sys_nanosleep,
};

/* Host syscall entry point used by kernel code under test */
int64_t syscall(uint64_t nr, uint64_t a1, uint64_t a2, uint64_t a3,
                uint64_t a4, uint64_t a5, uint64_t a6) {
    if (nr >= sizeof(syscall_table)/sizeof(syscall_table[0])) {
        return -1; /* ENOSYS */
    }
    if (!syscall_table[nr]) {
        return -1;
    }
    return syscall_table[nr](a1, a2, a3, a4, a5, a6);
}

/* Test helpers */
static int test_count = 0;
static int pass_count = 0;

#define TEST_ASSERT(cond, msg) do { \
    test_count++; \
    if (cond) { \
        pass_count++; \
        printf("PASS: %s\n", msg); \
    } else { \
        printf("FAIL: %s\n", msg); \
    } \
} while(0)

/* Unit tests */
static void test_syscall_invalid_number(void) {
    int64_t ret = syscall(999, 0, 0, 0, 0, 0, 0);
    TEST_ASSERT(ret == -1, "invalid syscall number returns ENOSYS");
}

static void test_syscall_getpid(void) {
    int64_t ret = syscall(SYS_GETPID, 0, 0, 0, 0, 0, 0);
    TEST_ASSERT(ret == 42, "getpid returns fixed test PID");
}

static void test_syscall_yield(void) {
    int64_t ret = syscall(SYS_YIELD, 0, 0, 0, 0, 0, 0);
    TEST_ASSERT(ret == 0, "yield returns success");
}

static void test_syscall_read_stub(void) {
    char buf[16];
    int64_t ret = syscall(SYS_READ, 0, (uint64_t)buf, 16, 0, 0, 0);
    TEST_ASSERT(ret == -1, "read stub returns ENOSYS");
}

static void test_syscall_write_stub(void) {
    const char *msg = "test";
    int64_t ret = syscall(SYS_WRITE, 1, (uint64_t)msg, 4, 0, 0, 0);
    TEST_ASSERT(ret == -1, "write stub returns ENOSYS");
}

static void test_syscall_open_stub(void) {
    int64_t ret = syscall(SYS_OPEN, (uint64_t)"/dev/null", 0, 0, 0, 0, 0);
    TEST_ASSERT(ret == -1, "open stub returns ENOSYS");
}

static void test_syscall_close_stub(void) {
    int64_t ret = syscall(SYS_CLOSE, 3, 0, 0, 0, 0, 0);
    TEST_ASSERT(ret == -1, "close stub returns ENOSYS");
}

static void test_syscall_nanosleep_stub(void) {
    struct timespec req = {.tv_sec = 0, .tv_nsec = 1000000};
    struct timespec rem;
    int64_t ret = syscall(SYS_NANOSLEEP, (uint64_t)&req, (uint64_t)&rem, 0, 0, 0, 0);
    TEST_ASSERT(ret == 0, "nanosleep stub returns success");
}

int main(void) {
    printf("Running Skynet syscall stub tests...\n\n");

    test_syscall_invalid_number();
    test_syscall_getpid();
    test_syscall_yield();
    test_syscall_read_stub();
    test_syscall_write_stub();
    test_syscall_open_stub();
    test_syscall_close_stub();
    test_syscall_nanosleep_stub();

    printf("\nResults: %d/%d passed\n", pass_count, test_count);
    return (pass_count == test_count) ? 0 : 1;
}
