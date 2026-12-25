/*
 * Copyright (c) 2023 Your Company Name. All rights reserved.
 *
 * This program is free software; you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation; either version 2 of the License, or
 * (at your option) any later version.
 */

#include <stdint.h>
#include <stdbool.h>
#include <time.h>

struct pr_pacer {
    uint64_t last_pr_time;
    uint64_t min_interval_ns;
};

void pr_pacer_init(struct pr_pacer *pacer, uint64_t min_interval_ns) {
    pacer->last_pr_time = 0;
    pacer->min_interval_ns = min_interval_ns;
}

bool pr_pacer_should_pr(const struct pr_pacer *pacer) {
    if (pacer->last_pr_time == 0) {
        return true;
    }
    uint64_t now = get_current_time_ns();
    return (now - pacer->last_pr_time) >= pacer->min_interval_ns;
}

void pr_pacer_update(struct pr_pacer *pacer) {
    pacer->last_pr_time = get_current_time_ns();
}

uint64_t get_current_time_ns(void) {
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return (uint64_t)ts.tv_sec * 1000000000ULL + ts.tv_nsec;
}
