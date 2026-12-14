#include <stdint.h>
static int32_t det2(int32_t a,int32_t b,int32_t c,int32_t d){return a*d-b*c;}
int main(void){
    if(det2(1,2,3,4)!= -2) return 1;
    if(det2(5,6,7,8)!= -2) return 2;
    return 0;
}
