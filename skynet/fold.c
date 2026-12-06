#include <stdint.h>
#include <stdbool.h>

typedef struct {
    int64_t value;
    bool is_const;
} BytecodeNode;

static BytecodeNode fold_add(BytecodeNode a, BytecodeNode b) {
    if (a.is_const && b.is_const) {
        return (BytecodeNode){a.value + b.value, true};
    }
    return (BytecodeNode){0, false};
}

static BytecodeNode fold_sub(BytecodeNode a, BytecodeNode b) {
    if (a.is_const && b.is_const) {
        return (BytecodeNode){a.value - b.value, true};
    }
    return (BytecodeNode){0, false};
}

static BytecodeNode fold_mul(BytecodeNode a, BytecodeNode b) {
    if (a.is_const && b.is_const) {
        return (BytecodeNode){a.value * b.value, true};
    }
    return (BytecodeNode){0, false};
}

BytecodeNode fold_expr(BytecodeNode a, BytecodeNode b, int op) {
    switch (op) {
        case 0: return fold_add(a, b);
        case 1: return fold_sub(a, b);
        case 2: return fold_mul(a, b);
        default: return (BytecodeNode){0, false};
    }
}

int main(void) {
    BytecodeNode a = {5, true};
    BytecodeNode b = {3, true};
    BytecodeNode res = fold_expr(a, b, 0);
    if (res.is_const && res.value == 8) {
        return 0;
    }
    return 1;
}
