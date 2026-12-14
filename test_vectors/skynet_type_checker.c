/* basic type checker test vectors for Skynet */
static int skynet_tc_vec1(void) { return 0; }
static int skynet_tc_vec2(void) { return 1; }
int run_skynet_type_checker_tests(void) {
    if (skynet_tc_vec1() != 0) return 0;
    if (skynet_tc_vec2() != 1) return 0;
    return 1;
}
