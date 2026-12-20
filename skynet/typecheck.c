#include <stdint.h>

typedef enum {
    T_INT,
    T_FLOAT,
    T_UNIT
} TypeKind;

typedef struct {
    TypeKind kind;
    char unit[8];
} Type;

int typecheck_add(const Type *a, const Type *b, Type *out) {
    if (a->kind == T_UNIT && b->kind == T_UNIT) {
        if (a->unit[0] != b->unit[0]) return -1;
        out->kind = T_UNIT;
        for (int i = 0; i < 8; i++) out->unit[i] = a->unit[i];
        return 0;
    }
    if (a->kind == T_INT && b->kind == T_INT) {
        out->kind = T_INT;
        return 0;
    }
    if (a->kind == T_FLOAT && b->kind == T_FLOAT) {
        out->kind = T_FLOAT;
        return 0;
    }
    if ((a->kind == T_INT && b->kind == T_FLOAT) || (a->kind == T_FLOAT && b->kind == T_INT)) {
        out->kind = T_FLOAT;
        return 0;
    }
    return -1;
}

int typecheck_sub(const Type *a, const Type *b, Type *out) {
    return typecheck_add(a, b, out);
}
