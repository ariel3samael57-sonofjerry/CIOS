#include <stdio.h>
#include <string.h>
#include <stdlib.h>

typedef enum {
    TYPE_INT,
    TYPE_FLOAT,
    TYPE_BOOL,
    TYPE_STRING,
    TYPE_ERROR
} Type;

Type parse_type(const char *s) {
    if (strcmp(s, "int") == 0) return TYPE_INT;
    if (strcmp(s, "float") == 0) return TYPE_FLOAT;
    if (strcmp(s, "bool") == 0) return TYPE_BOOL;
    if (strcmp(s, "string") == 0) return TYPE_STRING;
    return TYPE_ERROR;
}

int main(void) {
    int failures = 0;

    if (parse_type("int") != TYPE_INT) {
        printf("FAIL: int\n");
        failures++;
    }
    if (parse_type("float") != TYPE_FLOAT) {
        printf("FAIL: float\n");
        failures++;
    }
    if (parse_type("bool") != TYPE_BOOL) {
        printf("FAIL: bool\n");
        failures++;
    }
    if (parse_type("string") != TYPE_STRING) {
        printf("FAIL: string\n");
        failures++;
    }
    if (parse_type("unknown") != TYPE_ERROR) {
        printf("FAIL: unknown\n");
        failures++;
    }

    if (failures > 0) return 1;
    printf("PASS\n");
    return 0;
}
