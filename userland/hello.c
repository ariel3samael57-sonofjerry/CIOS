#include "libc.h"

int main(int argc, char **argv) {
    (void)argc; (void)argv;
    print("Hello from CIOS userspace!\n");
    print("pid=");
    print_dec(getpid());
    print(" ticks=");
    print_dec(getticks());
    print("\n");

    int fd = open("hello.txt");
    if (fd >= 0) {
        char buf[128];
        long n = read(fd, buf, sizeof(buf) - 1);
        if (n > 0) {
            buf[n] = 0;
            print("read hello.txt: ");
            print(buf);
        }
        close(fd);
    } else {
        print("open hello.txt failed\n");
    }

    print("userland ok — exiting\n");
    return 0;
}
