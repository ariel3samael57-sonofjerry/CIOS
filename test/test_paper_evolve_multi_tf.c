#include "walkforward.h"
int main(void) {
    struct signal s = multi_tf_aggregate(PAPER_MODE);
    return walkforward_run(&s) == 0 ? 0 : 1;
}
