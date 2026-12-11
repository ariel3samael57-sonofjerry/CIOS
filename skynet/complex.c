typedef struct { double re, im; } cpx;

cpx cpx_add(cpx a, cpx b) { cpx r = {a.re + b.re, a.im + b.im}; return r; }
cpx cpx_mul(cpx a, cpx b) {
    cpx r = {a.re * b.re - a.im * b.im, a.re * b.im + a.im * b.re};
    return r;
}
cpx cpx_scale(cpx a, double s) { cpx r = {a.re * s, a.im * s}; return r; }
