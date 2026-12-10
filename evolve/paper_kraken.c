#include <stdint.h>
int kraken_detect(uint32_t y, uint32_t m, uint32_t d) {
  if ((m==1&&d==1)||(m==4&&d==1)||(m==7&&d==4)||(m==10&&d==31)) return 1;
  if ((m==11&&d==27)||(m==12&&d==25)) return 1;
  return 0;
}
