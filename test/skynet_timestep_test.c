#include <stdio.h>
int main(void) {
    int t = 0;
    for (int i = 0; i < 3; i++) t += 1;
    return (t == 3) ? 0 : 1;
}
