#include <stdio.h>
#include <stdlib.h>
#include "static_analysis.h"

int main(void) {
    const char *code = "int main() { return 0; }";
    struct analysis_result result;

    if (analyze_code(code, &result) != 0) {
        fprintf(stderr, "analyze_code failed\n");
        return 1;
    }

    if (result.function_count != 1) {
        fprintf(stderr, "expected 1 function, got %d\n", result.function_count);
        return 1;
    }

    if (result.has_main != 1) {
        fprintf(stderr, "expected has_main to be 1\n");
        return 1;
    }

    return 0;
}
