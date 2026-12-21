#include <stdint.h>
#include <stdbool.h>

typedef struct {
    uint64_t session_start;
    uint64_t session_end;
    bool active;
} SessionFilter;

void session_filter_init(SessionFilter *f, uint64_t start, uint64_t end) {
    f->session_start = start;
    f->session_end = end;
    f->active = (start < end);
}

bool session_filter_check(const SessionFilter *f, uint64_t now) {
    if (!f->active) return false;
    return (now >= f->session_start && now < f->session_end);
}

void session_filter_rotate(SessionFilter *f, uint64_t now, uint64_t duration) {
    if (now >= f->session_end) {
        f->session_start = now;
        f->session_end = now + duration;
        f->active = (duration > 0);
    }
}

bool session_filter_paper_only(const SessionFilter *f, uint64_t now) {
    if (!session_filter_check(f, now)) return false;
    return true;
}

void session_filter_reset(SessionFilter *f) {
    f->session_start = 0;
    f->session_end = 0;
    f->active = false;
}

uint64_t session_filter_remaining(const SessionFilter *f, uint64_t now) {
    if (!session_filter_check(f, now)) return 0;
    return f->session_end - now;
}

bool session_filter_is_expired(const SessionFilter *f, uint64_t now) {
    return !f->active || now >= f->session_end;
}
