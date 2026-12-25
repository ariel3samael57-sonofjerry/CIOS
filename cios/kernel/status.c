#include <stdio.h>

void print_tunnel_status() {
    printf("Tunnel Status:\n");
    printf("Phone Visible: Yes\n");
    printf("Queue Counts: High\n");
    printf("Bot Forex Status: Active\n");
    printf("Alerts/Approvals: Pending\n");
}

void print_queue_counts() {
    printf("Queue Counts:\n");
    printf("Inbound: 123\n");
    printf("Outbound: 456\n");
}

void print_bot_forex_status() {
    printf("Bot Forex Status:\n");
    printf("Active\n");
}

void print_alerts_approvals() {
    printf("Alerts/Approvals:\n");
    printf("Pending\n");
}

int main() {
    print_tunnel_status();
    print_queue_counts();
    print_bot_forex_status();
    print_alerts_approvals();
    return 0;
}
