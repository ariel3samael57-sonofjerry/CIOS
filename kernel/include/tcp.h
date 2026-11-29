#pragma once
#include <stdint.h>

#define IP_PROTO_TCP 6

/* Retransmission timeout (RFC 6298), in timer ticks. The PIT runs at
 * 100 Hz, so one tick is 10 ms. */
#define TCP_RTO_INIT 100 /* 1 s */
#define TCP_RTO_MIN 20   /* 200 ms */
#define TCP_RTO_MAX 6000 /* 60 s */
#define TCP_RTX_MAX 5    /* give up after 5 retransmissions */

/* Congestion control: one segment, and the initial slow-start
 * threshold (effectively "no threshold" until a loss sets it). */
#define TCP_MSS 512
#define TCP_SSTHRESH_INIT 65535

/* Maximum segment lifetime: 30 s at 100 Hz. TIME_WAIT is 2*MSL. */
#define TCP_MSL_TICKS 3000

/* Out-of-order queue: one slot holds a whole full-window segment
 * (the receive window is at most sizeof(rx), so 512 is enough). */
#define TCP_OOO_SLOTS 4
#define TCP_OOO_MAX 512

struct tcp_ooo {
    uint32_t seq;
    uint32_t len;
    uint8_t data[TCP_OOO_MAX];
    int used;
};

enum tcp_state {
    TCP_CLOSED = 0,
    TCP_SYN_SENT,
    TCP_LISTEN,
    TCP_ESTABLISHED,
    TCP_FIN_WAIT, /* legacy; unused, kept so values stay stable */
    TCP_FIN_WAIT_1,
    TCP_FIN_WAIT_2,
    TCP_CLOSING,
    TCP_TIME_WAIT,
    TCP_CLOSE_WAIT,
    TCP_LAST_ACK
};

struct tcp_pcb {
    int used;
    int state;
    uint32_t local_ip, remote_ip;
    uint16_t local_port, remote_port;
    uint32_t snd_nxt, rcv_nxt;
    uint32_t snd_una; /* oldest unacknowledged sequence number */
    /* RTO estimation (RFC 6298), all in ticks. */
    uint32_t srtt;   /* smoothed RTT, 0 until the first sample */
    uint32_t rttvar; /* RTT variation */
    uint32_t rto;    /* current retransmission timeout */
    /* Congestion control (NewReno, RFC 6582). */
    uint32_t cwnd;     /* congestion window, bytes */
    uint32_t ssthresh; /* slow-start threshold, bytes */
    uint32_t dupacks;  /* consecutive duplicate ACKs */
    uint32_t recover;  /* snd_nxt at fast-retransmit entry, 0 if not recovering */
    uint32_t snd_wnd;  /* peer's advertised receive window, bytes */
    /* FIN handling. */
    uint64_t tw_deadline; /* timer_ticks() value at which TIME_WAIT ends */
    int close_pending;    /* FIN requested: send it once data is out */
    /* Send buffer: unacked data in order, starting at snd_una. */
    uint8_t snd_buf[2048];
    uint32_t snd_len;
    /* Retransmission timer: the oldest unacked segment. Its payload
     * is re-read from snd_buf (data) or empty (SYN/FIN). */
    uint32_t rtx_len;   /* payload length of the tracked segment */
    uint32_t rtx_seq;   /* sequence number of the tracked segment */
    uint32_t rtx_flags; /* flags of the tracked segment */
    int rtx_pending;    /* a segment is outstanding and timed */
    int rtx_no_sample;  /* tracked segment was re-armed: no RTT sample */
    uint64_t rtx_deadline; /* timer_ticks() value at which to retransmit */
    uint64_t rtx_sent_at;  /* timer_ticks() when it last went out */
    int rtx_count;         /* retransmissions of this segment */
    struct tcp_ooo ooo[TCP_OOO_SLOTS]; /* out-of-order segments */
    uint8_t rx[512];
    uint32_t rx_len;
};

void tcp_init(void);
int  tcp_connect(uint32_t dst_ip, uint16_t dst_port);
int  tcp_listen(uint16_t port); /* passive open, returns pcb id */
int  tcp_accept(int listen_id); /* returns connected pcb or -1 */
int  tcp_send(int id, const void *data, uint32_t len);
int  tcp_recv(int id, void *buf, uint32_t max); /* bytes or 0 */
int  tcp_close(int id);
int  tcp_handle(const uint8_t *ip, uint32_t iplen, uint32_t src_ip, uint32_t dst_ip);
int  tcp_state_of(int id);
void tcp_report(void);
/* poll stack helper */
void tcp_tick(void);
