int bytecode_loop_numeric_ops(void) {
    int pc = 0, acc = 0, i = 0;
    for (i = 0; i < 8; i++) {
        acc += (pc * 3) - 1;
        pc++;
    }
    return acc == 84;
}
