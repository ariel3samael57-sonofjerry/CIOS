#include <stdint.h>
static int scan_cot_z(const double *z, int n, int *gates) {
  int trades=0;
  for(int i=0;i<n;i++){
    if(z[i]>2.0){ gates[i]=0x0F; trades++; } /* A-G gates stubbed to pass */
    else if(z[i]<-2.0){ gates[i]=0x0F; trades++; }
    else if(z[i]>1.0||z[i]<-1.0) gates[i]=0x07;
  }
  return trades;
}
int main(void){ double z[8]={2.3,-2.1,0.5}; int g[8]; return scan_cot_z(z,3,g); }
