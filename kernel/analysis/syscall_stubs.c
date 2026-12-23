/* Static analysis pass for kernel syscall stubs */
/* Freestanding C11, no libc */

#include <stddef.h>
#include <stdint.h>

#define MAX_SYSCALLS 256
#define MAX_STUB_SIZE 64

struct syscall_stub {
    uint16_t number;
    uint8_t  code[MAX_STUB_SIZE];
    size_t   size;
    int      valid;
};

static struct syscall_stub stubs[MAX_SYSCALLS];
static size_t stub_count = 0;

static int
stub_has_ret(const uint8_t *code, size_t size)
{
    for (size_t i = 0; i + 1 < size; i++) {
        if (code[i] == 0xC3 || code[i] == 0xCB || code[i] == 0xC2 || code[i] == 0xCA)
            return 1;
    }
    return 0;
}

static int
stub_clobbers_callee_saved(const uint8_t *code, size_t size)
{
    for (size_t i = 0; i < size; i++) {
        if (code[i] == 0x50 || code[i] == 0x51 || code[i] == 0x52 || code[i] == 0x53 ||
            code[i] == 0x55 || code[i] == 0x56 || code[i] == 0x57)
            return 1;
    }
    return 0;
}

int
analysis_register_syscall_stub(uint16_t number, const uint8_t *code, size_t size)
{
    if (stub_count >= MAX_SYSCALLS || size > MAX_STUB_SIZE)
        return -1;

    stubs[stub_count].number = number;
    for (size_t i = 0; i < size; i++)
        stubs[stub_count].code[i] = code[i];
    stubs[stub_count].size = size;
    stubs[stub_count].valid = 1;
    stub_count++;
    return 0;
}

int
analysis_validate_stubs(void)
{
    int errors = 0;

    for (size_t i = 0; i < stub_count; i++) {
        if (!stubs[i].valid)
            continue;

        if (!stub_has_ret(stubs[i].code, stubs[i].size)) {
            errors++;
        }

        if (stub_clobbers_callee_saved(stubs[i].code, stubs[i].size)) {
            errors++;
        }

        if (stubs[i].size < 2) {
            errors++;
        }
    }

    return errors;
}

size_t
analysis_stub_count(void)
{
    return stub_count;
}

const struct syscall_stub *
analysis_get_stub(size_t index)
{
    if (index >= stub_count)
        return NULL;
    return &stubs[index];
}
