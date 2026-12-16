typedef struct {int m,l,t;} dim;
int dim_eq(dim a,dim b){return a.m==b.m&&a.l==b.l&&a.t==b.t;}
dim dim_mul(dim a,dim b){dim r={a.m+b.m,a.l+b.l,a.t+b.t};return r;}
