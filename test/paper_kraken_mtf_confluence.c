#include "cios_test.h"

static int test_mtf_confluence(void) {
    int score = mtf_confluence_score(4, 2, 1);
    return score == 7 ? 0 : 1;
}

int main(void) {
    return test_mtf_confluence();
}
