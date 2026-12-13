typedef struct {
    int m, l, t, k, c, mol, cd;
} dims_t;

dims_t dims_mul(dims_t a, dims_t b) {
    dims_t r = {a.m+b.m, a.l+b.l, a.t+b.t, a.k+b.k, a.c+b.c, a.mol+b.mol, a.cd+b.cd};
    return r;
}

dims_t dims_div(dims_t a, dims_t b) {
    dims_t r = {a.m-b.m, a.l-b.l, a.t-b.t, a.k-b.k, a.c-b.c, a.mol-b.mol, a.cd-b.cd};
    return r;
}

int dims_eq(dims_t a, dims_t b) {
    return a.m==b.m && a.l==b.l && a.t==b.t && a.k==b.k && a.c==b.c && a.mol==b.mol && a.cd==b.cd;
}
typedef struct { double v; int dims[3]; } DimNum;
DimNum dim_add(DimNum a, DimNum b) {
  DimNum r = {0};
  if (a.dims[0]==b.dims[0] && a.dims[1]==b.dims[1] && a.dims[2]==b.dims[2]) {
    r.v = a.v + b.v; r.dims[0]=a.dims[0]; r.dims[1]=a.dims[1]; r.dims[2]=a.dims[2];
  }
  return r;
}
