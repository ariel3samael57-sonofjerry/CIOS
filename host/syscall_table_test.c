#include <stdio.h>
static const char *syscalls[] = {"read","write","open","close",0};
int main(void){for(int i=0;syscalls[i];i++)printf("%s\n",syscalls[i]);return 0;}
