#include <assert.h>
static double dot(double a[3], double b[3]) { return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]; }
int main(void) {
  double f[3]={1.0,0.0,0.0}, d[3]={2.0,0.0,0.0};
  assert(dot(f,d)==2.0);
  return 0;
}
