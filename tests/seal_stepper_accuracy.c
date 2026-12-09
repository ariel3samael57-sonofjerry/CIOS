#include <assert.h>
int main(void) {
  double t=0,dt=0.01; int steps=0;
  while(t<1.0){ t+=dt; steps++; }
  assert(steps==100);
  return 0;
}
