#include <stdio.h>
#include <string.h>

int main(int argc, char **argv) {
    if (argc != 3) {
        fprintf(stderr, "usage: evolve-archive-diff <archive1> <archive2>\n");
        return 1;
    }
    FILE *f1 = fopen(argv[1], "rb");
    FILE *f2 = fopen(argv[2], "rb");
    if (!f1 || !f2) return 2;
    /* minimal byte diff count */
    size_t d = 0;
    int c1, c2;
    while ((c1 = fgetc(f1)) != EOF && (c2 = fgetc(f2)) != EOF) if (c1 != c2) d++;
    printf("%zu\n", d);
    return 0;
}
