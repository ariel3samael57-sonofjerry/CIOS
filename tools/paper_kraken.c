#include <stdio.h>
int main(void) {
    for (int r=0; r<3; r++) {
        printf("regime %d mu=%.2f sigma=%.2f\n", r, 0.01*r, 0.02*(r+1));
        for (int i=0; i<100; i++) printf("%d,%.4f\n", i, (r*0.5)+((i%10)*0.01));
    }
    return 0;
}
