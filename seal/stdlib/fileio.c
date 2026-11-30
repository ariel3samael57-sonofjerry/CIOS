#include <stdio.h>
#include <stdlib.h>
#include <string.h>

int seal_file_read(const char *filename, char **buffer) {
    FILE *file = fopen(filename, "r");
    if (!file) return -1;

    fseek(file, 0, SEEK_END);
    long length = ftell(file);
    fseek(file, 0, SEEK_SET);

    *buffer = malloc(length + 1);
    if (!*buffer) {
        fclose(file);
        return -1;
    }

    fread(*buffer, 1, length, file);
    (*buffer)[length] = '\0';
    fclose(file);
    return 0;
}

int seal_file_write(const char *filename, const char *buffer) {
    FILE *file = fopen(filename, "w");
    if (!file) return -1;

    int result = fputs(buffer, file) != EOF;
    fclose(file);
    return result ? 0 : -1;
}
