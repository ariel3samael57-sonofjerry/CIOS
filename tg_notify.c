#include <stdint.h>
#include <stdbool.h>

typedef struct {
    uint32_t total_sent;
    uint32_t digest_sent;
    uint32_t alert_sent;
    uint32_t last_digest_hour;
    uint32_t last_alert_hour;
    bool alert_pending;
    char last_alert_msg[128];
} TgNotifyState;

static const uint32_t TG_MAX_PER_HOUR = 20;
static const uint32_t TG_DIGEST_RESERVED = 2;

bool tg_notify_send(TgNotifyState *s, uint32_t current_hour, bool is_digest, const char *msg) {
    if (!s || !msg) return false;

    if (current_hour != s->last_alert_hour) {
        s->last_alert_hour = current_hour;
        s->alert_sent = 0;
        s->alert_pending = false;
    }

    if (is_digest) {
        if (current_hour == s->last_digest_hour) return false;
        if (s->total_sent >= TG_MAX_PER_HOUR) return false;
        s->total_sent++;
        s->digest_sent++;
        s->last_digest_hour = current_hour;
        return true;
    }

    if (s->alert_sent >= (TG_MAX_PER_HOUR - TG_DIGEST_RESERVED)) return false;

    if (s->alert_pending && s->last_alert_msg[0] == msg[0]) {
        return false;
    }

    s->alert_sent++;
    s->total_sent++;
    s->alert_pending = true;
    for (int i = 0; i < 127 && msg[i]; i++) {
        s->last_alert_msg[i] = msg[i];
    }
    s->last_alert_msg[127] = '\0';
    return true;
}
