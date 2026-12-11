#include <stdint.h>
static int regime_switch(int price[], int n) {
  int brk=0, mr=0;
  for(int i=2;i<n;i++){
    if(price[i]>price[i-1]&&price[i-1]>price[i-2]) brk++;
    else if(price[i]<price[i-1]&&price[i-1]<price[i-2]) mr++;
  }
  return brk>mr?1:0;
}
int main(void){int p[8]={100,101,103,102,101,99,98,100};return regime_switch(p,8);}
