#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <fcntl.h>
#include <unistd.h>

int main() {
    const char *mount_point = "/mnt";
    const char *file_path = "/mnt/test.txt";

    // Create a temporary directory to act as a mount point
    if (mkdir(mount_point, 0755) != 0) {
        perror("Failed to create mount point");
        return EXIT_FAILURE;
    }

    // Mount a virtual filesystem at the mount point
    if (mount("tmpfs", mount_point, "tmpfs", 0, NULL) != 0) {
        perror("Failed to mount filesystem");
        rmdir(mount_point);
        return EXIT_FAILURE;
    }

    // Open a file within the mounted filesystem
    int fd = open(file_path, O_CREAT | O_WRONLY, 0644);
    if (fd == -1) {
        perror("Failed to open file");
        umount(mount_point);
        rmdir(mount_point);
        return EXIT_FAILURE;
    }

    close(fd);
    umount(mount_point);
    rmdir(mount_point);

    printf("Path walk across mounts test passed.\n");
    return EXIT_SUCCESS;
}
