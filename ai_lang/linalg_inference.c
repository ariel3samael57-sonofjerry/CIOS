#include "compiler.h"

Type infer_linalg(Type a, Type b) {
    if (a.kind == MATRIX && b.kind == MATRIX)
        return matrix_type(a.rows, b.cols);
    if (a.kind == VECTOR && b.kind == MATRIX)
        return vector_type(b.cols);
    return error_type();
}
