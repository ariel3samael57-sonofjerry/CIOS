typedef struct { double v; int dim[7]; } Unit;
Unit unit_mul(Unit a, Unit b) {
  Unit r = {a.v*b.v, {0}};
  for(int i=0;i<7;i++) r.dim[i]=a.dim[i]+b.dim[i];
  return r;
}
