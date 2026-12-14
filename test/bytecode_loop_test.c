int bytecode_loop_test(void) {
    unsigned char bc[4] = {0x01,0x02,0x03,0x00};
    int pc = 0, acc = 0;
    while (pc < 4 && bc[pc]) {
        acc += bc[pc++];
    }
    return acc;
}
