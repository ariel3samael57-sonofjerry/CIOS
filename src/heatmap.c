#include <stdio.h>
int main(void) {
    puts("sharpe,sortino,param1,param2");
    for (int i = 0; i < 3; i++) {
        for (int j = 0; j < 3; j++) {
            printf("%.2f,%.2f,%d,%d\n", 1.0 + i*0.1, 0.8 + j*0.05, i, j);
        }
    }
    return 0;
}
