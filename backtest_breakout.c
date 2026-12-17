#include <stdio.h>
int main(void) {
  double px[] = {100,101,103,102,105};
  int n = 5, look = 2;
  for(int i=look;i<n;i++) if(px[i]>px[i-look]) puts("breakout");
  return 0;
}
