#include <stdio.h>
#include <stdlib.h>
#include <time.h>

#define HEARTBEAT_INTERVAL 60 // seconds
#define ALERT_TIMEOUT 300    // seconds

void send_alert(const char *message) {
    printf("Alert sent: %s\n", message);
}

int check_host_status() {
    // Simulate host status check
    return rand() % 2; // 0 for down, 1 for up
}

void disaster_out_of_band_alert() {
    time_t last_heartbeat = time(NULL);

    while (1) {
        if (!check_host_status()) {
            time_t current_time = time(NULL);
            if ((current_time - last_heartbeat) > ALERT_TIMEOUT) {
                send_alert("Host is down. Please investigate.");
                break;
            }
        } else {
            last_heartbeat = time(NULL);
        }

        sleep(HEARTBEAT_INTERVAL);
    }
}

int main() {
    srand(time(NULL));
    disaster_out_of_band_alert();
    return 0;
}
