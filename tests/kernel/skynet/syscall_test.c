#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <sys/syscall.h>

int main() {
    // Test syscall stubs here
    long result = syscall(SYS_getpid);
    if (result == -1) {
        perror("syscall");
        return EXIT_FAILURE;
    }
    printf("PID: %ld\n", result);

    // Additional syscalls can be tested similarly
    // long result2 = syscall(SYS_open, "test.txt", O_RDONLY);
    // if (result2 == -1) {
    //     perror("syscall");
    //     return EXIT_FAILURE;
    // }
    // printf("File descriptor: %ld\n", result2);

    return EXIT_SUCCESS;
}

