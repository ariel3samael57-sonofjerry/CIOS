#include <stdio.h>
#include <stdlib.h>
#include <string.h>

/* Mock SEAL resource type checker interface */
typedef enum {
    SEAL_TYPE_OK,
    SEAL_TYPE_MISMATCH,
    SEAL_TYPE_NULL,
    SEAL_TYPE_OVERFLOW
} seal_type_result_t;

seal_type_result_t seal_check_resource_type(const char *type_name, size_t size) {
    if (type_name == NULL) return SEAL_TYPE_NULL;
    if (size > 1024) return SEAL_TYPE_OVERFLOW;
    if (strcmp(type_name, "int") == 0 && size != 4) return SEAL_TYPE_MISMATCH;
    if (strcmp(type_name, "string") == 0 && size == 0) return SEAL_TYPE_MISMATCH;
    return SEAL_TYPE_OK;
}

static int tests_passed = 0;
static int tests_failed = 0;

#define ASSERT_EQ(expected, actual) do { \
    if ((expected) == (actual)) { tests_passed++; } \
    else { tests_failed++; printf("FAIL: %s:%d expected %d got %d\n", __FILE__, __LINE__, (int)(expected), (int)(actual)); } \
} while(0)

int main(void) {
    /* Edge case: NULL type name */
    ASSERT_EQ(SEAL_TYPE_NULL, seal_check_resource_type(NULL, 4));

    /* Edge case: size overflow */
    ASSERT_EQ(SEAL_TYPE_OVERFLOW, seal_check_resource_type("int", 1025));

    /* Edge case: int with wrong size */
    ASSERT_EQ(SEAL_TYPE_MISMATCH, seal_check_resource_type("int", 8));

    /* Edge case: string with zero size */
    ASSERT_EQ(SEAL_TYPE_MISMATCH, seal_check_resource_type("string", 0));

    /* Edge case: valid int */
    ASSERT_EQ(SEAL_TYPE_OK, seal_check_resource_type("int", 4));

    /* Edge case: valid string */
    ASSERT_EQ(SEAL_TYPE_OK, seal_check_resource_type("string", 10));

    /* Edge case: unknown type */
    ASSERT_EQ(SEAL_TYPE_OK, seal_check_resource_type("unknown", 4));

    /* Edge case: boundary size 1024 */
    ASSERT_EQ(SEAL_TYPE_OK, seal_check_resource_type("int", 1024));

    /* Edge case: boundary size 1025 */
    ASSERT_EQ(SEAL_TYPE_OVERFLOW, seal_check_resource_type("int", 1025));

    printf("Tests passed: %d, failed: %d\n", tests_passed, tests_failed);
    return tests_failed == 0 ? 0 : 1;
}
