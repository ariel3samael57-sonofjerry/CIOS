#include "skynet.h"

static float skynet_fadd(float a, float b) { return a + b; }
static float skynet_fsub(float a, float b) { return a - b; }
static float skynet_fmul(float a, float b) { return a * b; }
static float skynet_fdiv(float a, float b) { return b != 0.0f ? a / b : 0.0f; }

void skynet_register_float_ops(bytecode_vm *vm) {
    vm->op_fadd = skynet_fadd;
    vm->op_fsub = skynet_fsub;
    vm->op_fmul = skynet_fmul;
    vm->op_fdiv = skynet_fdiv;
}
