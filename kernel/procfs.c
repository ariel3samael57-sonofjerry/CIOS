#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

static void print_proc_status(int pid) {
    printf("Pid: %d\n", pid);
    printf("State: S\n");
    printf("TTY: ?\n");
    printf("Time: 0:00:00\n");
    printf("Threads: 1\n");
}

static void print_mem_info() {
    FILE *fp;
    char buffer[1024];

    fp = fopen("/proc/meminfo", "r");
    if (fp == NULL) {
        perror("Failed to open /proc/meminfo");
        return;
    }

    while (fgets(buffer, sizeof(buffer), fp)) {
        printf("%s", buffer);
    }

    fclose(fp);
}

void procfs_init() {
    int pid = getpid();
    printf("[procfs] Initializing procfs...\n");
    printf("[procfs] Creating /proc/%d/status\n", pid);
    print_proc_status(pid);
    printf("[procfs] Creating /proc/meminfo\n");
    print_mem_info();
}

int main() {
    procfs_init();
    return 0;
}
