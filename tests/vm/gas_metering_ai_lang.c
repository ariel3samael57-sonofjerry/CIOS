#include <cios/vm.h>
#include <cios/test.h>
#include <stdint.h>
#include <string.h>

static void test_gas_metering_basic(void) {
    struct cios_vm *vm = cios_vm_create(CIOS_VM_KIND_AI_LANG);
    CIOS_TEST_ASSERT(vm != NULL);

    uint64_t gas_limit = 100000;
    uint64_t gas_used = 0;
    int rc = cios_vm_set_gas_limit(vm, gas_limit);
    CIOS_TEST_ASSERT(rc == 0);

    const char *contract = "fn main() -> u64 { 42 }";
    rc = cios_vm_load_ai_lang(vm, contract, strlen(contract));
    CIOS_TEST_ASSERT(rc == 0);

    rc = cios_vm_execute(vm, &gas_used);
    CIOS_TEST_ASSERT(rc == 0);
    CIOS_TEST_ASSERT(gas_used > 0);
    CIOS_TEST_ASSERT(gas_used <= gas_limit);

    cios_vm_destroy(vm);
}

static void test_gas_metering_exhaustion(void) {
    struct cios_vm *vm = cios_vm_create(CIOS_VM_KIND_AI_LANG);
    CIOS_TEST_ASSERT(vm != NULL);

    uint64_t gas_limit = 100;
    uint64_t gas_used = 0;
    int rc = cios_vm_set_gas_limit(vm, gas_limit);
    CIOS_TEST_ASSERT(rc == 0);

    const char *contract = "fn main() -> u64 { let mut x = 0; loop { x = x + 1; } }";
    rc = cios_vm_load_ai_lang(vm, contract, strlen(contract));
    CIOS_TEST_ASSERT(rc == 0);

    rc = cios_vm_execute(vm, &gas_used);
    CIOS_TEST_ASSERT(rc == CIOS_ERR_GAS_EXHAUSTED);
    CIOS_TEST_ASSERT(gas_used == gas_limit);

    cios_vm_destroy(vm);
}

static void test_gas_metering_nested_calls(void) {
    struct cios_vm *vm = cios_vm_create(CIOS_VM_KIND_AI_LANG);
    CIOS_TEST_ASSERT(vm != NULL);

    uint64_t gas_limit = 50000;
    uint64_t gas_used = 0;
    int rc = cios_vm_set_gas_limit(vm, gas_limit);
    CIOS_TEST_ASSERT(rc == 0);

    const char *contract =
        "fn fib(n: u64) -> u64 { if n <= 1 { n } else { fib(n-1) + fib(n-2) } }"
        "fn main() -> u64 { fib(10) }";
    rc = cios_vm_load_ai_lang(vm, contract, strlen(contract));
    CIOS_TEST_ASSERT(rc == 0);

    rc = cios_vm_execute(vm, &gas_used);
    CIOS_TEST_ASSERT(rc == 0);
    CIOS_TEST_ASSERT(gas_used > 0);
    CIOS_TEST_ASSERT(gas_used <= gas_limit);

    cios_vm_destroy(vm);
}

static void test_gas_metering_storage_ops(void) {
    struct cios_vm *vm = cios_vm_create(CIOS_VM_KIND_AI_LANG);
    CIOS_TEST_ASSERT(vm != NULL);

    uint64_t gas_limit = 20000;
    uint64_t gas_used = 0;
    int rc = cios_vm_set_gas_limit(vm, gas_limit);
    CIOS_TEST_ASSERT(rc == 0);

    const char *contract =
        "fn main() -> u64 {"
        "  storage.write(0x1, 0x42);"
        "  let v = storage.read(0x1);"
        "  v"
        "}";
    rc = cios_vm_load_ai_lang(vm, contract, strlen(contract));
    CIOS_TEST_ASSERT(rc == 0);

    rc = cios_vm_execute(vm, &gas_used);
    CIOS_TEST_ASSERT(rc == 0);
    CIOS_TEST_ASSERT(gas_used > 100);
    CIOS_TEST_ASSERT(gas_used <= gas_limit);

    cios_vm_destroy(vm);
}

int main(void) {
    cios_test_run(test_gas_metering_basic);
    cios_test_run(test_gas_metering_exhaustion);
    cios_test_run(test_gas_metering_nested_calls);
    cios_test_run(test_gas_metering_storage_ops);
    return cios_test_summary();
}
