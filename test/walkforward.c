#include <stdint.h>
static int triple_ema_walkforward(const double *p, int n) {
    if (!p || n < 30) return 0;
    double e1=0,e2=0,e3=0; int sig=0;
    for(int i=0;i<n;i++){
        e1 = 0.1*p[i] + 0.9*e1;
        e2 = 0.1*e1 + 0.9*e2;
        e3 = 0.1*e2 + 0.9*e3;
        if(i>29) sig = (e1>e2 && e2>e3) ? 1 : (e1<e2 && e2<e3) ? -1 : sig;
    }
    return sig; /* paper only, no live */
}
