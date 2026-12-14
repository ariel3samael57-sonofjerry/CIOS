#include <stdbool.h>
static int rsi(int *p, int n) { int g=0,l=0; for(int i=1;i<n;i++){int d=p[i]-p[i-1]; if(d>0)g+=d;else l-=d;} return l?100*g/(g+l):50; }
bool mtf_rsi_div(int *p1,int n1,int *p2,int n2){ return rsi(p1,n1)>70 && rsi(p2,n2)<30; }
int main(void){ int a[]={1,2,3,4,5},b[]={10,9,8,7,6}; return mtf_rsi_div(a,5,b,5)?0:1; }
