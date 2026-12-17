#include <stdint.h>
static uint64_t gas;
void vm_gas_meter(uint64_t cost){gas+=cost;if(gas>1000000)/*rollback*/;}
int main(void){gas=0;vm_gas_meter(1);return gas==1?0:1;}
