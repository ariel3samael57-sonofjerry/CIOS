#include <stdio.h>
int main(void) {
    for (int t = 0; t < 1000; t++) {
        printf("%d,10000.%d,10001.%d,5,3\n", t, t%10, t%10);
    }
    return 0;
}
