#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <fcntl.h>
#include <unistd.h>

int main() {
    const char *image_path = "path/to/tiny_fat_image.img";
    int fd = open(image_path, O_RDONLY);
    if (fd == -1) {
        perror("Failed to open FAT image");
        return EXIT_FAILURE;
    }

    // Simulate reading from the FAT image
    char buffer[512];
    ssize_t bytes_read = read(fd, buffer, sizeof(buffer));
    if (bytes_read == -1) {
        perror("Failed to read from FAT image");
        close(fd);
        return EXIT_FAILURE;
    }

    printf("Read %zd bytes from FAT image\n", bytes_read);
    close(fd);
    return EXIT_SUCCESS;
}
