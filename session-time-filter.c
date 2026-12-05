#include <time.h>
#include <stdbool.h>

bool is_session_active(time_t session_start, time_t session_end) {
    time_t now = time(NULL);
    return now >= session_start && now <= session_end;
}

bool is_within_session(int session_id, int day_of_week, int hour, int minute) {
    // Define session times based on session_id
    // Example: session 1 is from 9 AM to 5 PM Monday to Friday
    if (session_id == 1) {
        time_t start = timegm(NULL, &minute, &hour, &day_of_week, &0, NULL);
        time_t end = timegm(NULL, &minute, &hour + 8, &day_of_week, &0, NULL);
        return is_session_active(start, end);
    }
    // Add more sessions as needed
    return false;
}

// Example usage
int main() {
    int day_of_week = 1; // Monday
    int hour = 10;
    int minute = 0;
    int session_id = 1;
    return is_within_session(session_id, day_of_week, hour, minute) ? 0 : 1;
}
