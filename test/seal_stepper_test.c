#include <assert.h>
int main(void){double t=0,dt=0.01;for(int i=0;i<100;i++)t+=dt;assert(t==1.0);return 0;}
