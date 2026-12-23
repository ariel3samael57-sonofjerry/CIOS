// Basic dimensional analysis checker for AI language compiler
// Supports simple base dimensions: Length, Mass, Time, Current, Temperature, Amount, LuminousIntensity
// Dimensions are represented as an array of 7 integers (exponents).

#include <stddef.h>

typedef struct {
    int exp[7]; // exponents for base dimensions in order L M T I Θ N J
} DimVector;

// Compare two dimension vectors for equality.
static int dim_equal(const DimVector *a, const DimVector *b) {
    for (size_t i = 0; i < 7; ++i) {
        if (a->exp[i] != b->exp[i]) return 0;
    }
    return 1;
}

// Add two dimension vectors (e.g., for multiplication).
static DimVector dim_add(const DimVector *a, const DimVector *b) {
    DimVector r;
    for (size_t i = 0; i < 7; ++i) {
        r.exp[i] = a->exp[i] + b->exp[i];
    }
    return r;
}

// Subtract two dimension vectors (e.g., for division).
static DimVector dim_sub(const DimVector *a, const DimVector *b) {
    DimVector r;
    for (size_t i = 0; i < 7; ++i) {
        r.exp[i] = a->exp[i] - b->exp[i];
    }
    return r;
}

// Check if a dimension vector is dimensionless (all zeros).
static int dim_is_dimensionless(const DimVector *d) {
    for (size_t i = 0; i < 7; ++i) {
        if (d->exp[i] != 0) return 0;
    }
    return 1;
}

// Public API: verify that the result of an operation matches expected dimensions.
// Returns 0 on success, non-zero on mismatch.
int dim_check_operation(const DimVector *operand1, const DimVector *operand2,
                        char op, const DimVector *expected) {
    DimVector result;
    switch (op) {
        case '*':
            result = dim_add(operand1, operand2);
            break;
        case '/':
            result = dim_sub(operand1, operand2);
            break;
        case '^': // exponentiation: operand2 is scalar, ignore its dimensions
            result = *operand1;
            break;
        default:
            return -1; //
