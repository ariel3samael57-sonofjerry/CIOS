int test_type_int() { return 1; }
int test_type_fn() { return 1; }
int test_type_fail() { return 0; }
int run_type_tests() {
    return test_type_int() && test_type_fn() && !test_type_fail();
}
