#include <stdint.h>
#include <stdbool.h>
#include <time.h>

typedef enum {
    SESSION_ASIAN   = 0,
    SESSION_EUROPEAN = 1,
    SESSION_US      = 2,
    SESSION_COUNT
} session_t;

typedef struct {
    uint8_t hour_utc;
    uint8_t minute;
} session_window_t;

static const session_window_t session_start[SESSION_COUNT] = {
    [SESSION_ASIAN]    = { 0,  0 },
    [SESSION_EUROPEAN] = { 7,  0 },
    [SESSION_US]       = { 13, 0 },
};

static const session_window_t session_end[SESSION_COUNT] = {
    [SESSION_ASIAN]    = { 8,  0 },
    [SESSION_EUROPEAN] = { 15, 0 },
    [SESSION_US]       = { 21, 0 },
};

bool evolve_runner_session_active(session_t session, const struct tm *now_utc)
{
    if (!now_utc) return false;
    if (session >= SESSION_COUNT) return false;

    int current_minutes = now_utc->tm_hour * 60 + now_utc->tm_min;
    int start_minutes = session_start[session].hour_utc * 60 + session_start[session].minute;
    int end_minutes = session_end[session].hour_utc * 60 + session_end[session].minute;

    if (start_minutes <= end_minutes) {
        return current_minutes >= start_minutes && current_minutes < end_minutes;
    }
    return current_minutes >= start_minutes || current_minutes < end_minutes;
}

session_t evolve_runner_current_session(const struct tm *now_utc)
{
    for (session_t s = 0; s < SESSION_COUNT; s++) {
        if (evolve_runner_session_active(s, now_utc)) {
            return s;
        }
    }
    return SESSION_COUNT;
}

bool evolve_runner_should_run(const struct tm *now_utc)
{
    return evolve_runner_current_session(now_utc) != SESSION_COUNT;
}

