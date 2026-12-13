typedef struct { double re, im; int err; } cpx;
static inline cpx cpx_err(int e) { cpx z = {0,0,e}; return z; }
static inline cpx cpx_add(cpx a, cpx b) {
    if (a.err) return a; if (b.err) return b;
    cpx r = {a.re+b.re, a.im+b.im, 0}; return r;
}
