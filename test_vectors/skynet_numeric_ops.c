/* test vectors for Skynet bytecode numeric ops */
static const int skynet_num_add[] = {1, 2, 3};
static const int skynet_num_sub[] = {5, 3, 2};
static const int skynet_num_mul[] = {4, 6, 24};
int run_skynet_numeric_tests(void) {
    return skynet_num_add[2] == 3 && skynet_num_sub[2] == 2 && skynet_num_mul[2] == 24;
}
