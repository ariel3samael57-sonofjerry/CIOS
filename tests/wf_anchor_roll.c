#include <assert.h>
static int anchored(int w){return w*2;}
static int rolling(int w){return w+1;}
int main(void){
  assert(anchored(5)==10);
  assert(rolling(5)==6);
  return 0;
}
