/*
 * Copyright (c) 2023 Your Company Name. All rights reserved.
 *
 * This software is provided "as is" and any express or implied warranties,
 * including, but not limited to, the implied warranties of merchantability
 * and fitness for a particular purpose are disclaimed. In no event shall
 * the authors or copyright holders be liable for any direct, indirect,
 * incidental, special, exemplary, or consequential damages (including, but
 * not limited to, procurement of substitute goods or services; loss of use,
 * data, or profits; or business interruption) however caused and on any
 * theory of liability, whether in contract, strict liability, or tort
 * (including negligence or otherwise) arising in any way out of the use of
 * this software, even if advised of the possibility of such damage.
 */

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

#define MAX_BACKENDS 10
#define MAX_NAME_LEN 32

typedef struct {
    char name[MAX_NAME_LEN];
    int attempts;
    int successes;
    double latency_p50;
    double latency_p95;
    int quota_events;
} BackendStats;

BackendStats backend_stats[MAX_BACKENDS] = {0};

void update_backend_stats(const char *name, int attempt, int success, double latency_p50, double latency_p95, int quota_events) {
    for (int i = 0; i < MAX_BACKENDS; ++i) {
        if (strcmp(backend_stats[i].name, name) == 0) {
            backend_stats[i].attempts += attempt;
            backend_stats[i].successes += success;
            backend_stats[i].latency_p50 += latency_p50;
            backend_stats[i].latency_p95 += latency_p95;
            backend_stats[i].quota_events += quota_events;
            return;
        }
    }
}

void print_dashboard() {
    printf("Backend Dashboard:\n");
    for (int i = 0; i < MAX_BACKENDS; ++i) {
        if (strlen(backend_stats[i].name) > 0) {
            printf("%s: Attempts=%d Successes=%d Latency P50=%.2fms P95=%.2fms Quota Events=%d\n",
                   backend_stats[i].name,
                   backend_stats[i].attempts,
                   backend_stats[i].successes,
                   backend_stats[i].latency_p50 / backend_stats[i].attempts,
                   backend_stats[i].latency_p95 / backend_stats[i].attempts,
                   backend_stats[i].quota_events);
        }
    }
}

int main() {
    // Example usage
    update_backend_stats("xAI", 10, 8, 100.5, 200.3, 2);
    update_backend_stats("Groq", 5, 4, 150.2, 250.1, 1);
    print_dashboard();
    return 0;
}
