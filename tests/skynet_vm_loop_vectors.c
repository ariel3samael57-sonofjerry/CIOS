/* Job #2613: test vectors for the Skynet VM dispatch loop (lang/skynet/vm.c).
 * Each vector is a program plus the expected exec status, final stack, ip
 * and halted flag. Built with -DSKY_VM_NO_MAIN so vm.c's own self-test main()
 * is left out.
 * Job #3255: vm_exec() now runs only verified code. Every vector goes
 * through vm_verify() first; programs the verifier rejects statically carry
 * want_verify (and want_ip = the rejected instruction) instead of a runtime
 * fault, and vm_exec() must refuse them. */
#define SKY_VM_NO_MAIN
#include "../lang/skynet/vm.c"
#include <stdio.h>

struct ins { OpCode op; int32_t arg; };
struct vec {
    const char *name;
    struct ins code[8];
    int n;
    size_t stack_cap;
    int want_rc;
    int want_depth;            /* -1 = don't care */
    int32_t want_top;          /* checked when want_depth > 0 */
    int want_ip;               /* -1 = don't care */
    int want_halted;
    int want_verify;           /* VERIFY_OK unless the verifier rejects it */
};

static const struct vec vecs[] = {
    {"halt stops the loop; later ops are not run",
     {{OP_PUSH, 7}, {OP_HALT, 0}, {OP_PUSH, 9}, {OP_ADD, 0}}, 4, 8, 0, 1, 7, 2, 1},
    {"falling off the end without HALT is ok",
     {{OP_PUSH, 2}, {OP_PUSH, 3}, {OP_ADD, 0}}, 3, 8, 0, 1, 5, 3, 0},
    {"empty program", {{OP_HALT, 0}}, 0, 8, 0, 0, 0, 0, 0},
    {"sub order is a - b", {{OP_PUSH, 10}, {OP_PUSH, 4}, {OP_SUB, 0}, {OP_HALT, 0}}, 4, 8, 0, 1, 6, 4, 1},
    {"div truncates toward zero", {{OP_PUSH, -7}, {OP_PUSH, 2}, {OP_DIV, 0}, {OP_HALT, 0}}, 4, 8, 0, 1, -3, 4, 1},
    {"swap", {{OP_PUSH, 1}, {OP_PUSH, 2}, {OP_SWAP, 0}, {OP_HALT, 0}}, 4, 8, 0, 2, 1, 4, 1},
    {"pop on empty stack is rejected", {{OP_POP, 0}, {OP_HALT, 0}}, 2, 8, -3, -1, 0, 0, 0, VERIFY_UNDERFLOW},
    {"add with one operand is rejected", {{OP_PUSH, 1}, {OP_ADD, 0}}, 2, 8, -3, -1, 0, 1, 0, VERIFY_UNDERFLOW},
    {"dup on empty is rejected", {{OP_DUP, 0}}, 1, 8, -3, -1, 0, 0, 0, VERIFY_UNDERFLOW},
    {"swap with one is rejected", {{OP_PUSH, 1}, {OP_SWAP, 0}}, 2, 8, -3, -1, 0, 1, 0, VERIFY_UNDERFLOW},
    {"divide by zero faults", {{OP_PUSH, 1}, {OP_PUSH, 0}, {OP_DIV, 0}}, 3, 8, -1, -1, 0, 3, 0},
    {"INT32_MIN / -1 faults", {{OP_PUSH, INT32_MIN}, {OP_PUSH, -1}, {OP_DIV, 0}}, 3, 8, -1, -1, 0, 3, 0},
    {"add wraps mod 2^32", {{OP_PUSH, INT32_MAX}, {OP_PUSH, 1}, {OP_ADD, 0}, {OP_HALT, 0}}, 4, 8, 0, 1, INT32_MIN, 4, 1},
    {"mul wraps mod 2^32", {{OP_PUSH, 65536}, {OP_PUSH, 65536}, {OP_MUL, 0}, {OP_HALT, 0}}, 4, 8, 0, 1, 0, 4, 1},
    {"stack overflow at cap is rejected", {{OP_PUSH, 1}, {OP_PUSH, 2}, {OP_PUSH, 3}}, 3, 2, -3, 0, 0, 2, 0, VERIFY_OVERFLOW},
    {"unknown opcode is rejected", {{(OpCode)99, 0}, {OP_HALT, 0}}, 2, 8, -3, -1, 0, 0, 0, VERIFY_BAD_OPCODE},
    {"jump past the end is rejected", {{OP_JMP, 7}, {OP_HALT, 0}}, 2, 8, -3, -1, 0, 0, 0, VERIFY_BAD_JUMP},
    {"negative jump is rejected", {{OP_PUSH, 0}, {OP_JZ, -1}}, 2, 8, -3, -1, 0, 1, 0, VERIFY_BAD_JUMP},
    {"paths joining at different depths are rejected",
     {{OP_PUSH, 0}, {OP_JZ, 3}, {OP_PUSH, 9}, {OP_HALT, 0}}, 4, 8, -3, -1, 0, 3, 0, VERIFY_DEPTH_MISMATCH},
    {"a loop that grows the stack is rejected", {{OP_PUSH, 1}, {OP_JMP, 0}}, 2, 8, -3, -1, 0, 0, 0, VERIFY_DEPTH_MISMATCH},
    {"jz taken skips the add", {{OP_PUSH, 7}, {OP_PUSH, 0}, {OP_JZ, 5}, {OP_PUSH, 1}, {OP_ADD, 0}, {OP_HALT, 0}}, 6, 8, 0, 1, 7, 6, 1},
    {"jz falls through on nonzero", {{OP_PUSH, 7}, {OP_PUSH, 1}, {OP_JZ, 5}, {OP_PUSH, 1}, {OP_ADD, 0}, {OP_HALT, 0}}, 6, 8, 0, 1, 8, 6, 1},
};

static int run_vec(const struct vec *v) {
    VM vm;
    if (vm_init(&vm, 16, v->stack_cap) != 0) return 1;
    for (int i = 0; i < v->n; i++) vm_emit(&vm, v->code[i].op, v->code[i].arg);
    int ver = vm_verify(&vm);
    if (ver != v->want_verify || (ver != VERIFY_OK && (int)vm.bad_ip != v->want_ip)) {
        fprintf(stderr, "FAIL %s: verify=%d (want %d) bad_ip=%zu\n", v->name, ver, v->want_verify, vm.bad_ip);
        vm_free(&vm);
        return 1;
    }
    int rc = vm_exec(&vm);
    if (ver != VERIFY_OK) {     /* rejected code must never run */
        int bad = rc != VM_ERR_UNVERIFIED || vm.ip != 0 || vm.stack_size != 0;
        if (bad) fprintf(stderr, "FAIL %s: unverified code ran (rc=%d)\n", v->name, rc);
        vm_free(&vm);
        return bad;
    }
    int bad = rc != v->want_rc || vm.halted != v->want_halted ||
              (v->want_ip >= 0 && (int)vm.ip != v->want_ip) ||
              (v->want_depth >= 0 && (int)vm.stack_size != v->want_depth) ||
              (v->want_depth > 0 && vm.stack[vm.stack_size - 1] != v->want_top);
    if (bad)
        fprintf(stderr, "FAIL %s: rc=%d ip=%zu depth=%zu halted=%d top=%d\n", v->name, rc,
                vm.ip, vm.stack_size, vm.halted, vm.stack_size ? vm.stack[vm.stack_size - 1] : 0);
    vm_free(&vm);
    return bad;
}

int main(void) {
    int fails = 0;
    for (size_t i = 0; i < sizeof vecs / sizeof vecs[0]; i++) fails += run_vec(&vecs[i]);

    /* long straight-line program: sum 1..500 through 999 dispatches */
    VM vm;
    if (vm_init(&vm, 1100, 4) != 0) return 1;
    vm_emit(&vm, OP_PUSH, 0);
    for (int i = 1; i <= 500; i++) { vm_emit(&vm, OP_PUSH, i); vm_emit(&vm, OP_ADD, 0); }
    vm_emit(&vm, OP_HALT, 0);
    if (vm_exec(&vm) != VM_ERR_UNVERIFIED) { fprintf(stderr, "FAIL exec before verify\n"); fails++; }
    if (vm_verify(&vm) != VERIFY_OK || vm.max_depth != 2) { fprintf(stderr, "FAIL long verify\n"); fails++; }
    if (vm_exec(&vm) != 0 || vm.stack_size != 1 || vm.stack[0] != 125250 || vm.ip != vm.code_size) {
        fprintf(stderr, "FAIL long program\n");
        fails++;
    }
    /* a halted VM does not run again until reset */
    vm_emit(&vm, OP_PUSH, 1);
    if (vm_exec(&vm) != 0 || vm.stack_size != 1) { fprintf(stderr, "FAIL re-exec after halt\n"); fails++; }
    /* after a reset, the edited program must be verified again */
    vm_reset(&vm);
    vm_emit(&vm, OP_PUSH, 1);
    if (vm_exec(&vm) != VM_ERR_UNVERIFIED) { fprintf(stderr, "FAIL edit needs re-verify\n"); fails++; }
    /* loop: x = 1; n = 5; while (n) { x *= 2; n -= 1; } -> 32, depth 3 */
    static const struct ins loop[] = {
        {OP_PUSH, 1}, {OP_PUSH, 5}, {OP_DUP, 0}, {OP_JZ, 11}, {OP_SWAP, 0}, {OP_PUSH, 2},
        {OP_MUL, 0}, {OP_SWAP, 0}, {OP_PUSH, 1}, {OP_SUB, 0}, {OP_JMP, 2}, {OP_POP, 0}, {OP_HALT, 0}};
    VM lp;
    if (vm_init(&lp, 16, 3) != 0) return 1;
    for (size_t i = 0; i < sizeof loop / sizeof loop[0]; i++) vm_emit(&lp, loop[i].op, loop[i].arg);
    lp.max_steps = 1000;
    if (vm_verify(&lp) != VERIFY_OK || lp.max_depth != 3 || vm_exec(&lp) != 0 ||
        lp.stack_size != 1 || lp.stack[0] != 32) { fprintf(stderr, "FAIL loop\n"); fails++; }
    vm_free(&lp);
    if (vm_init(&lp, 16, 2) != 0) return 1;          /* same loop, 2-slot stack */
    for (size_t i = 0; i < sizeof loop / sizeof loop[0]; i++) vm_emit(&lp, loop[i].op, loop[i].arg);
    if (vm_verify(&lp) != VERIFY_OVERFLOW) { fprintf(stderr, "FAIL loop needs depth 3\n"); fails++; }
    vm_free(&lp);
    /* an infinite loop verifies (depth-stable) and is stopped by max_steps */
    if (vm_init(&lp, 4, 2) != 0) return 1;
    vm_emit(&lp, OP_JMP, 0);
    lp.max_steps = 50;
    if (vm_verify(&lp) != VERIFY_OK || vm_exec(&lp) != VM_ERR_STEPS) { fprintf(stderr, "FAIL step bound\n"); fails++; }
    vm_free(&lp);
    /* emit past code_cap is refused */
    VM small;
    if (vm_init(&small, 1, 1) != 0) return 1;
    if (vm_emit(&small, OP_HALT, 0) != 0 || vm_emit(&small, OP_HALT, 0) != -1) {
        fprintf(stderr, "FAIL code cap\n");
        fails++;
    }
    vm_free(&small);
    vm_free(&vm);

    if (fails) { fprintf(stderr, "%d failure(s)\n", fails); return 1; }
    printf("skynet vm loop vectors: %zu + 8 ok\n", sizeof vecs / sizeof vecs[0]);
    return 0;
}
