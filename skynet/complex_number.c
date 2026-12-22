#include <stdio.h>

typedef struct {
    double real;
    double imag;
} ComplexNumber;

ComplexNumber complex_add(ComplexNumber a, ComplexNumber b) {
    return (ComplexNumber){a.real + b.real, a.imag + b.imag};
}

ComplexNumber complex_subtract(ComplexNumber a, ComplexNumber b) {
    return (ComplexNumber){a.real - b.real, a.imag - b.imag};
}

ComplexNumber complex_multiply(ComplexNumber a, ComplexNumber b) {
    return (ComplexNumber){
        a.real * b.real - a.imag * b.imag,
        a.real * b.imag + a.imag * b.real
    };
}

ComplexNumber complex_divide(ComplexNumber a, ComplexNumber b) {
    double denominator = b.real * b.real + b.imag * b.imag;
    if (denominator == 0) {
        printf("Error: Division by zero\n");
        return (ComplexNumber){0, 0};
    }
    return (ComplexNumber){
        (a.real * b.real + a.imag * b.imag) / denominator,
        (a.imag * b.real - a.real * b.imag) / denominator
    };
}

void print_complex(ComplexNumber c) {
    printf("%f + %fi\n", c.real, c.imag);
}
