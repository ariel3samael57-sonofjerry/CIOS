#include <stdint.h>
static int detect_cores(void){return 6;}
static int detect_ram_gb(void){return 12;}
void adapt_runtime(void){
  int cores=detect_cores();
  int ram=detect_ram_gb();
  int tier=(cores>=8&&ram>=16)?2:(cores>=4&&ram>=8)?1:0;
  (void)tier;
}
