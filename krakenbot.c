#include <stdio.h>
int ichimoku_cloud_filter(void) {
    /* stub */
    return 0;
}

#include <time.h>

static double total_pv;
static double total_vol;

double vwap_update(double price, double vol) {
    if (vol <= 0) return total_pv / (total_vol > 0 ? total_vol : 1);
    total_pv += price * vol;
    total_vol += vol;
    return total_pv / total_vol;
}

#define SESSION_START 1672531200 // 2023-01-01 00:00:00 UTC
#define SESSION_END 1672617600   // 2023-01-02 00:00:00 UTC

int is_session_open() {
    time_t now = time(NULL);
    return now >= SESSION_START && now < SESSION_END;
}

void krakenbot_process_order() {
    if (!is_session_open()) {
        printf("Session is closed. No order processed.\n");
        return;
    }
    // Process order logic here
    printf("Order processed.\n");
}

int main() {
    krakenbot_process_order();
    return 0;
}

This patch adds a session-based time filter to the paper krakenbot engine. The `is_session_open` function checks if the current time is within the specified session period. If the session is closed, the `krakenbot_process_order` function will not process any orders and will print a message indicating that the session is closed.
