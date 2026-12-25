#include <stdio.h>
#include <time.h>

typedef struct {
    char *name;
    time_t timestamp;
    double balance;
    double earnings;
    double payout_min;
    double gb_day[8];
    int cpu_usage;
    int ram_usage;
} EarningsData;

EarningsData proxyrack_peer = {
    "Proxyrack Peer",
    time(NULL),
    100.0,
    50.0,
    5.0,
    {0.0034, 0.0049, 0.0050, 0.0051, 0.0052, 0.0053, 0.0054, 0.0055},
    25,
    1024
};

EarningsData earnfm = {
    "EarnFM",
    time(NULL),
    200.0,
    100.0,
    0.0,
    {0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0},
    10,
    2048
};

void print_earnings(EarningsData *data) {
    printf("Name: %s\n", data->name);
    printf("Timestamp: %ld\n", data->timestamp);
    printf("Balance: %.2f\n", data->balance);
    printf("Earnings: %.2f\n", data->earnings);
    printf("Payout Min: %.2f\n", data->payout_min);
    printf("GB/day: ");
    for (int i = 0; i < 8; i++) {
        printf("%.4f ", data->gb_day[i]);
    }
    printf("\nCPU Usage: %d%%\n", data->cpu_usage);
    printf("RAM Usage: %d MB\n", data->ram_usage);
}

int main() {
    print_earnings(&proxyrack_peer);
    print_earnings(&earnfm);
    return 0;
}
