#include <stdio.h>
static int run_loops(void) {
    int sum = 0;
    for (int i = 0; i < 3; i++) sum += i;
    return sum == 3 ? 0 : 1;
}
int main(void) {
    return run_loops();
}
