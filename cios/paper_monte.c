#include <stdint.h>
static uint64_t mc_state=0x123456789abcdefULL;
double mc_noise_inject(double price,uint32_t seed){
 mc_state^=seed; mc_state*=6364136223846793005ULL; mc_state+=1;
 double n=((mc_state>>11)&0x1fffff)/2097152.0-0.5;
 return price*(1.0+n*0.001);
}
