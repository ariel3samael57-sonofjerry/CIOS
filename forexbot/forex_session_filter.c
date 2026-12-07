#include <stdio.h>
#include <stdbool.h>

// Function to check if two time ranges overlap
bool do_time_ranges_overlap(int start1, int end1, int start2, int end2) {
    return !(end1 < start2 || start1 > end2);
}

// Function to determine if the forex sessions of London and New York overlap
bool are_forex_sessions_overlapping(int london_start, int london_end, int ny_start, int ny_end) {
    // Adjust times to UTC for simplicity
    // London is UTC+1 during summer, UTC+0 during winter
    // New York is UTC-5 during summer, UTC-4 during winter
    // Assuming both are in their respective standard times for this example
    int adjusted_london_start = london_start;
    int adjusted_ny_start = ny_start;

    // Check if the sessions overlap
    return do_time_ranges_overlap(adjusted_london_start, london_end, adjusted_ny_start, ny_end);
}

int main() {
    int london_session_start = 9 * 60; // 9 AM in minutes since midnight
    int london_session_end = 17 * 60; // 5 PM in minutes since midnight
    int ny_session_start = 2 * 60;   // 2 AM in minutes since midnight
    int ny_session_end = 10 * 60;   // 10 AM in minutes since midnight

    if (are_forex_sessions_overlapping(london_session_start, london_session_end, ny_session_start, ny_session_end)) {
        printf("Forex sessions overlap.\n");
    } else {
        printf("Forex sessions do not overlap.\n");
    }

    return 0;
}
