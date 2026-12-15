static const int cross_a[3] = {1, 0, 0};
static const int cross_b[3] = {0, 1, 0};
static const int cross_exp[3] = {0, 0, 1};

int cross_check(void) {
    return cross_a[0]*cross_b[1] - cross_a[1]*cross_b[0] == cross_exp[2];
}
