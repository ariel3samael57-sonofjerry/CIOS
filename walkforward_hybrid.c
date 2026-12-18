#include <stdint.h>

typedef struct { double o,h,l,c; } bar_t;

static double breakout(const bar_t *b, int n) {
    double hi = b[0].h; for(int i=1;i<n;i++) if(b[i].h>hi)hi=b[i].h;
    return b[n-1].c > hi ? 1.0 : 0.0;
}

static double meanrev(const bar_t *b, int n) {
    double sum=0; for(int i=0;i<n;i++) sum+=b[i].c;
    double ma = sum/n; return b[n-1].c < ma ? 1.0 : -1.0;
}

double walkforward_hybrid(const bar_t *bars, int len, int win) {
    double equity=1.0;
    for(int i=win;i<len;i+=win) {
        double bo = breakout(&bars[i-win],win);
        double mr = meanrev(&bars[i-win],win);
        double sig = (bo+mr)/2.0;
        equity *= 1.0 + sig*(bars[i].c-bars[i-1].c)/bars[i-1].c;
    }
    return equity;
}
