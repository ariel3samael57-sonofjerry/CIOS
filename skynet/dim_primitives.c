typedef struct { double v; int dims[3]; } DimNum;
DimNum dim_add(DimNum a, DimNum b) {
  DimNum r = {0};
  if (a.dims[0]==b.dims[0] && a.dims[1]==b.dims[1] && a.dims[2]==b.dims[2]) {
    r.v = a.v + b.v; r.dims[0]=a.dims[0]; r.dims[1]=a.dims[1]; r.dims[2]=a.dims[2];
  }
  return r;
}
