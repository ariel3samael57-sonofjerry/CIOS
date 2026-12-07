#include <stdint.h>
static int ema_cross(int p_fast, int p_slow, const int32_t *px, int n) {
    int64_t ef=0, es=0, af=2*p_fast+1, as=2*p_slow+1;
    for(int i=0;i<n;i++){
        ef = (px[i]*af + ef*(af-2))/af;
        es = (px[i]*as + es*(as-2))/as;
        if(i> p_slow && ef>es && (i==0||ef<=es)) return 1;
    }
    return 0;
}
