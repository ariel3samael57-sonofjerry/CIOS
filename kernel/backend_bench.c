/* Unified backend quota benching */
/* Minimal freestanding implementation, no libc dependencies */
typedef unsigned long long uint64_t;
typedef unsigned char uint8_t;

/* Per-backend bench state */
struct backend_state {
    uint64_t reset_until; /* monotonic time when bench expires */
    uint8_t benched;      /* non-zero if currently benched */
};

/* Mark a backend as benched until now + reset_seconds */
static inline void bench_backend(struct backend_state *s, uint64_t now, uint64_t reset_seconds)
{
    s->benched = 1;
    s->reset_until = now + reset_seconds;
}

/* Query if a backend can be used at current time */
static inline int backend_is_available(const struct backend_state *s, uint64_t now)
{
    return (!s->benched) || (now >= s->reset_until);
}

/* Handle HTTP response codes that indicate quota or rate limits.
 * http_code: 402 (payment required), 429 (too many requests), 75 (custom backoff)
 * retry_after: seconds indicated by server; if zero, fallback to 60s.
 */
static inline void handle_backend_response(struct backend_state *s,
                                            uint64_t now,
                                            int http_code,
                                            uint64_t retry_after)
{
    if (http_code == 402 || http_code == 429 || http_code == 75) {
        uint64_t backoff = retry_after ? retry_after : 60ULL;
        bench_backend(s, now, backoff);
    }
}
/* End of backend_bench.c */
