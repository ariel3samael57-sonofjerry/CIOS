#include <stdint.h>
static uint32_t lcg(uint32_t *s){*s=*s*1664525u+1013904223u;return *s;}
int paper_monte_carlo_position(double cap,double equity,int trials){
  uint32_t s=123456789u;double sum=0.0;
  for(int i=0;i<trials;i++){
    double lev=(lcg(&s)%1000)/100.0;if(lev>cap)lev=cap;
    double ret=(lcg(&s)%200-100)/1000.0;sum+=equity*lev*ret;
  }
  return (int)(sum/trials);
}
