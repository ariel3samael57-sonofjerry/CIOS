typedef struct { int m, l, t; } dims;
int dims_eq(dims a, dims b) { return a.m==b.m && a.l==b.l && a.t==b.t; }
int check_mul(dims a, dims b, dims *r) {
    if (!r) return 0;
    r->m = a.m + b.m; r->l = a.l + b.l; r->t = a.t + b.t;
    return 1;
}
