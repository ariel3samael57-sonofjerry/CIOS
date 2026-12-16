#include <stdint.h>
int multisig_check(uint8_t* sigs, int n, uint8_t thresh) {
    int ok=0; for(int i=0;i<n;i++) if(sigs[i]) ok++;
    return ok>=thresh;
}
int main(void){ uint8_t s[3]={1,1,0}; return !multisig_check(s,3,2); }
