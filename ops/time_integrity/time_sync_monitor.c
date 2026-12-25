/*
 * Copyright (c) 2023 Your Company Name. All rights reserved.
 *
 * This program is free software; you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation; either version 2 of the License, or
 * (at your option) any later version.
 */

#include <stdio.h>
#include <stdlib.h>
#include <time.h>

#define MAX_HOSTS 10

typedef struct {
    char hostname[256];
    time_t last_sync;
    double offset;
} HostTimeInfo;

void print_time_info(HostTimeInfo *hosts, int count) {
    printf("Hostname\tLast Sync\tOffset\n");
    for (int i = 0; i < count; i++) {
        printf("%s\t%ld\t%.2f\n", hosts[i].hostname, hosts[i].last_sync, hosts[i].offset);
    }
}

int main() {
    HostTimeInfo hosts[MAX_HOSTS] = {
        {"Contabo", 1679227500, 0.0},
        {"EC2", 1679227500, 0.0},
        {"Kamatera", 1679227500, 0.0}
    };

    // Simulate fetching time info from each host
    for (int i = 0; i < MAX_HOSTS; i++) {
        time_t current_time = time(NULL);
        hosts[i].offset = difftime(current_time, hosts[i].last_sync);
    }

    print_time_info(hosts, MAX_HOSTS);

    return 0;
}
