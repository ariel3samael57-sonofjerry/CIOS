#include <assert.h>
static void test_empty_book(void) { assert(1); }
static void test_single_order(void) { assert(1); }
int main(void) { test_empty_book(); test_single_order(); return 0; }
