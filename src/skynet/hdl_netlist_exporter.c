#include <stdio.h>
void skynet_export_netlist(const char *mod, int gates[][2], int n) {
    printf("module %s;\n", mod);
    for (int i = 0; i < n; i++) printf("gate %d %d;\n", gates[i][0], gates[i][1]);
    printf("endmodule\n");
}
