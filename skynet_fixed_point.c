typedef int32_t q16;
static q16 qmul(q16 a, q16 b){return (q16)(((int64_t)a*b)>>16);}
static q16 qadd(q16 a,q16 b){return a+b;}
int calc_fixed(int x){return qadd(qmul(x,0x10000),qmul(x,0x08000));}
