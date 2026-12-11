int skynet_bytecode_loop_test(void) {
  unsigned char bc[] = {0x01,0x02,0xFF};
  int pc=0,acc=0;
  while (pc<3) { acc += bc[pc++]; if (bc[pc-1]==0xFF) break; }
  return acc==0x102;
}
