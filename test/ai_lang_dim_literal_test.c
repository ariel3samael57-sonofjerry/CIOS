#include <stdio.h>
#include <string.h>
#include <stdlib.h>

/* Stub for the parser function under test.
 * In a real scenario, this would include the actual header.
 * For this test, we define a minimal interface to test the logic.
 */

typedef struct {
    int dims[4];
    int count;
    int valid;
} DimLiteral;

/* Mock implementation of the parser to be tested */
int parse_dim_literal(const char *str, DimLiteral *out) {
    if (!str || !out) return 0;
    out->count = 0;
    out->valid = 1;
    
    const char *p = str;
    while (*p) {
        if (*p == '[') {
            p++;
            int val = 0;
            int has_digit = 0;
            while (*p && *p != ']') {
                if (*p >= '0' && *p <= '9') {
                    val = val * 10 + (*p - '0');
                    has_digit = 1;
                } else {
                    out->valid = 0;
                    return 0;
                }
                p++;
            }
            if (!has_digit) {
                out->valid = 0;
                return 0;
            }
            if (out->count < 4) {
                out->dims[out->count++] = val;
            } else {
                out->valid = 0;
                return 0;
            }
            if (*p == ']') p++;
