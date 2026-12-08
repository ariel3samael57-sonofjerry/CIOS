#include <stdio.h>

int main(int argc, char **argv) {
    if (argc < 2) return 1;
    FILE *f = fopen(argv[1], "w");
    if (!f) return 1;
    fputs("%PDF-1.4\n1 0 obj<<>>\nendobj\nxref\n0 2\n0000000000 65535 f \n0000000009 00000 n \ntrailer<< /Size 2 /Root 1 0 R >>\nstartxref\n53\n%%EOF\n", f);
    fclose(f);
    return 0;
}
