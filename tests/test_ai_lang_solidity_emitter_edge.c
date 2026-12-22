#include <stdio.h>

int main(void) {
    /* edge: empty contract */
    if (emit_solidity("") != 0) return 1;
    /* edge: oversized name */
    if (emit_solidity("contract XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX") == 0) return 1;
    /* edge: invalid pragma */
    if (emit_solidity("pragma solidity ^0.8.0;") != 0) return 1;
    puts("ok");
    return 0;
}
