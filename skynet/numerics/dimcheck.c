typedef struct { int m, kg, s; } dims;
int dims_eq(dims a, dims b) { return a.m==b.m && a.kg==b.kg && a.s==b.s; }
int dims_mul(dims a, dims b, dims *r) { r->m=a.m+b.m; r->kg=a.kg+b.kg; r->s=a.s+b.s; return 1; }
