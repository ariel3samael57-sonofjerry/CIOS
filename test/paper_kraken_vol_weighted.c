#include <stdio.h>
int main(void) {
    double v[] = {100,200,150};
    double f[] = {0.8,0.9,0.7};
    double wsum = 0, wfit = 0;
    for (int i=0; i<3; i++) { wsum += v[i]; wfit += v[i]*f[i]; }
    double res = wfit / wsum;
    return (res > 0.79 && res < 0.81) ? 0 : 1;
}
