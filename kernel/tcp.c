#include "include/tcp.h"
#include "include/ipv4.h"
#include "include/net.h"
#include "include/netcfg.h"
#include "include/journal.h"
#include "include/kernel.h"
#include <stdint.h>

#define TCP_MAX 4
static struct tcp_pcb pcbs[TCP_MAX];
static uint16_t ephemeral = 40000;

static void tcp_pcb_reset(struct tcp_pcb *p);

void tcp_init(void) {
    for (int i = 0; i < TCP_MAX; i++) {
        pcbs[i].used = 0;
        pcbs[i].state = TCP_CLOSED;
        pcbs[i].rx_len = 0;
        tcp_pcb_reset(&pcbs[i]);
    }
}

/* Fresh sequence/RTO state for a (re)used PCB slot. Slots are reused
 * after a close, so stale retransmit state must not survive. */
static void tcp_pcb_reset(struct tcp_pcb *p) {
    p->snd_una = 0;
    p->srtt = 0;
    p->rttvar = 0;
    p->rto = TCP_RTO_INIT;
    p->cwnd = TCP_MSS;
    p->ssthresh = TCP_SSTHRESH_INIT;
    p->dupacks = 0;
    p->recover = 0;
    p->snd_wnd = TCP_MSS;
    p->tw_deadline = 0;
    p->close_pending = 0;
    p->snd_len = 0;
    p->rtx_len = 0;
    p->rtx_seq = 0;
    p->rtx_flags = 0;
    p->rtx_pending = 0;
    p->rtx_no_sample = 0;
    p->rtx_deadline = 0;
    p->rtx_sent_at = 0;
    p->rtx_count = 0;
    for (int i = 0; i < TCP_OOO_SLOTS; i++) {
        p->ooo[i].used = 0;
        p->ooo[i].len = 0;
        p->ooo[i].seq = 0;
    }
}


static int alloc_pcb(void) {
    for (int i = 0; i < TCP_MAX; i++)
        if (!pcbs[i].used) return i;
    return -1;
}

/* Minimal TCP checksum (pseudo-header + segment) */
static uint16_t tcp_checksum(uint32_t src, uint32_t dst, const uint8_t *seg, uint32_t seglen) {
    uint32_t sum = 0;
    sum += (src >> 16) & 0xffff;
    sum += src & 0xffff;
    sum += (dst >> 16) & 0xffff;
    sum += dst & 0xffff;
    sum += IP_PROTO_TCP;
    sum += seglen;
    for (uint32_t i = 0; i + 1 < seglen; i += 2)
        sum += ((uint16_t)seg[i] << 8) | seg[i + 1];
    if (seglen & 1)
        sum += (uint16_t)seg[seglen - 1] << 8;
    while (sum >> 16)
        sum = (sum & 0xffff) + (sum >> 16);
    return (uint16_t)~sum;
}

/* Receive window: free space in the rx buffer. This is what we
 * advertise in outgoing segments and what bounds out-of-order
 * queueing. Computed on the fly so it can never go stale. */
static uint32_t tcp_rcv_wnd(const struct tcp_pcb *p) {
    return (uint32_t)sizeof(p->rx) - p->rx_len;
}

/* Deliver bytes into the rx buffer; returns bytes actually stored
 * (the rest does not fit and is left for the peer to retransmit). */
static uint32_t tcp_rx_deliver(struct tcp_pcb *p, const uint8_t *data, uint32_t len) {
    uint32_t free = tcp_rcv_wnd(p);
    uint32_t n = len < free ? len : free;
    for (uint32_t i = 0; i < n; i++)
        p->rx[p->rx_len + i] = data[i];
    p->rx_len += n;
    p->rcv_nxt += n;
    return n;
}

/* Drain queued out-of-order segments that now start at rcv_nxt. A
 * queued segment may only partly fit: the remainder stays queued
 * (still in order) for the next drain. */
static void tcp_ooo_drain(struct tcp_pcb *p) {
    for (;;) {
        int found = -1;
        for (int i = 0; i < TCP_OOO_SLOTS; i++)
            if (p->ooo[i].used && p->ooo[i].seq == p->rcv_nxt) { found = i; break; }
        if (found < 0) return;
        uint32_t n = tcp_rx_deliver(p, p->ooo[found].data, p->ooo[found].len);
        if (n == p->ooo[found].len) {
            p->ooo[found].used = 0;
            p->ooo[found].len = 0;
        } else {
            uint32_t rem = p->ooo[found].len - n;
            for (uint32_t i = 0; i < rem; i++)
                p->ooo[found].data[i] = p->ooo[found].data[n + i];
            p->ooo[found].seq += n;
            p->ooo[found].len = rem;
            return; /* rx is full; nothing else can drain */
        }
    }
}

/* Queue an out-of-order segment (already trimmed to the window).
 * Trims overlap with already-queued segments and drops exact
 * duplicates. Returns 1 if queued, 0 if dropped. */
static int tcp_ooo_queue(struct tcp_pcb *p, uint32_t seq, const uint8_t *data, uint32_t len) {
    for (int i = 0; i < TCP_OOO_SLOTS; i++) {
        if (!p->ooo[i].used) continue;
        uint32_t q = p->ooo[i].seq, qe = q + p->ooo[i].len;
        if (seq == q) return 0; /* exact duplicate */
        if (seq < qe && q < seq + len) {
            if (seq >= q) {
                /* Starts inside a queued segment: skip the overlap. */
                uint32_t skip = qe - seq;
                if (skip >= len) return 0;
                seq += skip;
                data += skip;
                len -= skip;
            } else {
                /* Ends inside a queued segment: trim the tail. */
                len = q - seq;
                if (len == 0) return 0;
            }
        }
    }
    if (len == 0 || len > TCP_OOO_MAX) return 0;
    for (int i = 0; i < TCP_OOO_SLOTS; i++) {
        if (p->ooo[i].used) continue;
        p->ooo[i].seq = seq;
        p->ooo[i].len = len;
        for (uint32_t j = 0; j < len; j++)
            p->ooo[i].data[j] = data[j];
        p->ooo[i].used = 1;
        return 1;
    }
    return 0; /* queue full */
}

static void tcp_send_pending(struct tcp_pcb *p);
static void tcp_rtx_retransmit(struct tcp_pcb *p);

/* Drop fully-acknowledged bytes from the send buffer. The acked
 * count can exceed snd_len: an ACK covering data + FIN counts the
 * FIN's sequence number, which is not in the buffer. Drain what is
 * there (clamp) instead of refusing and leaving stale bytes. */
static void tcp_snd_drain(struct tcp_pcb *p, uint32_t n) {
    if (n == 0) return;
    if (n > p->snd_len) n = p->snd_len;
    for (uint32_t i = n; i < p->snd_len; i++)
        p->snd_buf[i - n] = p->snd_buf[i];
    p->snd_len -= n;
}

/* Bytes we may still put on the wire: min(cwnd, snd_wnd) less what
 * is already in flight. */
static uint32_t tcp_allow(struct tcp_pcb *p) {
    uint32_t flight = p->snd_nxt - p->snd_una;
    uint32_t w = p->cwnd < p->snd_wnd ? p->cwnd : p->snd_wnd;
    return w > flight ? w - flight : 0;
}

/* Sequence number just past the buffered retransmit segment
 * (payload plus the SYN/FIN sequence consumption). */
static uint32_t tcp_rtx_end(const struct tcp_pcb *p) {
    return p->rtx_seq + p->rtx_len
        + ((p->rtx_flags & 0x02) ? 1 : 0)
        + ((p->rtx_flags & 0x01) ? 1 : 0);
}

/* Arm the retransmission timer for a freshly sent segment that
 * consumes sequence space (data, SYN, or FIN). Pure ACKs are not
 * timed. Only one segment is tracked: if one is already outstanding
 * it stays (it is the oldest unacked segment). The payload is not
 * copied here: data segments are re-read from the send buffer at
 * retransmit time, SYN/FIN carry no payload. */
static void tcp_rtx_arm(struct tcp_pcb *p, uint8_t flags, const void *payload, uint32_t plen, uint32_t seq) {
    (void)payload;
    if (!(plen > 0 || (flags & 0x02) || (flags & 0x01))) return;
    if (p->rtx_pending) return;
    p->rtx_len = plen;
    p->rtx_seq = seq;
    p->rtx_flags = flags;
    p->rtx_pending = 1;
    p->rtx_count = 0;
    p->rtx_no_sample = 0;
    if (p->rto < TCP_RTO_MIN || p->rto > TCP_RTO_MAX) p->rto = TCP_RTO_INIT;
    p->rtx_sent_at = timer_ticks();
    p->rtx_deadline = p->rtx_sent_at + p->rto;
}

/* RFC 6298 RTO update from one RTT sample (ticks). First sample
 * initializes; later samples use alpha=1/8, beta=1/4, K=4. */
static void tcp_rto_update(struct tcp_pcb *p, uint32_t rtt) {
    if (p->srtt == 0) {
        p->srtt = rtt;
        p->rttvar = rtt / 2;
    } else {
        uint32_t diff = p->srtt > rtt ? p->srtt - rtt : rtt - p->srtt;
        p->rttvar = (3 * p->rttvar + diff) / 4;
        p->srtt = (7 * p->srtt + rtt) / 8;
    }
    uint32_t inc = 4 * p->rttvar;
    if (inc < 1) inc = 1; /* RTO = SRTT + max(G, K*RTTVAR), G = 1 tick */
    uint32_t rto = p->srtt + inc;
    if (rto < TCP_RTO_MIN) rto = TCP_RTO_MIN;
    if (rto > TCP_RTO_MAX) rto = TCP_RTO_MAX;
    p->rto = rto;
}

/* A timeout (RTO expiry) is a congestion signal: halve the
 * threshold (but not below 2 MSS), drop to one MSS, leave fast
 * recovery and re-enter slow start. */
static void tcp_on_timeout(struct tcp_pcb *p) {
    uint32_t flight = p->snd_nxt - p->snd_una;
    p->ssthresh = flight / 2;
    if (p->ssthresh < 2 * TCP_MSS) p->ssthresh = 2 * TCP_MSS;
    p->cwnd = TCP_MSS;
    p->recover = 0;
    p->dupacks = 0;
}

/* Process the ACK field of an incoming segment (NewReno, RFC 6582):
 * advance snd_una, sample the RTT (Karn: only when the acked segment
 * was never retransmitted), maintain the retransmit timer, and drive
 * cwnd/ssthresh through slow start, congestion avoidance, fast
 * retransmit and fast recovery. */
static void tcp_on_ack(struct tcp_pcb *p, uint32_t ack) {
    if (ack > p->snd_nxt) return; /* invalid */
    if (ack == p->snd_una) {
        /* Duplicate ACK. */
        if (p->recover == 0) {
            p->dupacks++;
            if (p->dupacks == 3) {
                /* Fast retransmit: halve the threshold, inflate the
                 * window, resend the missing segment, enter recovery. */
                uint32_t flight = p->snd_nxt - p->snd_una;
                p->ssthresh = flight / 2;
                if (p->ssthresh < 2 * TCP_MSS) p->ssthresh = 2 * TCP_MSS;
                p->cwnd = p->ssthresh + 3 * TCP_MSS;
                p->recover = p->snd_nxt;
                journal_log(0, "tcp fast retransmit");
                tcp_rtx_retransmit(p);
                tcp_send_pending(p);
            } else {
                /* A duplicate ACK can also carry a window update
                 * (peer reopened a closed window): flush buffered
                 * data and any deferred FIN. */
                tcp_send_pending(p);
            }
        } else {
            /* In fast recovery: each dup ACK inflates cwnd by one
             * MSS (a segment left the network), so new data may go. */
            p->cwnd += TCP_MSS;
            tcp_send_pending(p);
        }
        return;
    }
    /* New ACK: ack > snd_una. */
    uint64_t now = timer_ticks();
    if (p->rtx_pending && p->rtx_count == 0 && !p->rtx_no_sample
            && ack >= tcp_rtx_end(p) && now >= p->rtx_sent_at)
        tcp_rto_update(p, (uint32_t)(now - p->rtx_sent_at));
    uint32_t advanced = ack - p->snd_una;
    p->snd_una = ack;
    tcp_snd_drain(p, advanced);
    p->dupacks = 0;
    if (p->rtx_pending && ack >= tcp_rtx_end(p)) {
        p->rtx_pending = 0;
        p->rtx_count = 0;
    }
    if (p->rtx_pending == 0 && p->snd_una < p->snd_nxt) {
        /* More data is outstanding: track the next segment. It was
         * sent earlier, so it yields no RTT sample. */
        p->rtx_seq = p->snd_una;
        p->rtx_len = p->snd_nxt - p->snd_una;
        if (p->rtx_len > TCP_MSS) p->rtx_len = TCP_MSS;
        p->rtx_flags = 0x18;
        p->rtx_pending = 1;
        p->rtx_count = 0;
        p->rtx_no_sample = 1;
        p->rtx_deadline = now + p->rto;
    }
    if (p->recover != 0) {
        if (ack < p->recover) {
            /* Partial ACK: retransmit the next missing segment and
             * stay in fast recovery. */
            journal_log(0, "tcp partial ACK");
            tcp_rtx_retransmit(p);
        } else {
            /* Full ACK: leave fast recovery, cwnd = ssthresh. */
            p->recover = 0;
            p->cwnd = p->ssthresh;
        }
    } else if (p->cwnd < p->ssthresh) {
        p->cwnd += TCP_MSS; /* slow start: one MSS per ACK */
    } else {
        p->cwnd += (TCP_MSS * TCP_MSS) / p->cwnd; /* congestion avoidance */
    }
    tcp_send_pending(p);
}

static int tcp_output_seq(struct tcp_pcb *p, uint8_t flags, const void *payload, uint32_t plen, uint32_t seq, int advance) {
    uint8_t seg[20 + 1400];
    uint32_t seglen = 20 + plen;
    if (seglen > sizeof(seg)) return -1;
    uint16_t sport = p->local_port;
    uint16_t dport = p->remote_port;
    seg[0] = (sport >> 8) & 0xff; seg[1] = sport & 0xff;
    seg[2] = (dport >> 8) & 0xff; seg[3] = dport & 0xff;
    seg[4] = (seq >> 24) & 0xff; seg[5] = (seq >> 16) & 0xff;
    seg[6] = (seq >> 8) & 0xff;  seg[7] = seq & 0xff;
    uint32_t ack = p->rcv_nxt;
    seg[8] = (ack >> 24) & 0xff; seg[9] = (ack >> 16) & 0xff;
    seg[10] = (ack >> 8) & 0xff; seg[11] = ack & 0xff;
    seg[12] = (5 << 4); /* data offset 5 dwords */
    seg[13] = flags;
    uint32_t wnd = tcp_rcv_wnd(p);
    seg[14] = (wnd >> 8) & 0xff; seg[15] = wnd & 0xff; /* receive window */
    seg[16] = 0; seg[17] = 0; /* checksum */
    seg[18] = 0; seg[19] = 0; /* urg */
    for (uint32_t i = 0; i < plen; i++)
        seg[20 + i] = ((const uint8_t *)payload)[i];
    uint32_t self = netcfg_self();
    uint16_t csum = tcp_checksum(self, p->remote_ip, seg, seglen);
    seg[16] = (csum >> 8) & 0xff;
    seg[17] = csum & 0xff;
    int r = ipv4_send(p->remote_ip, IP_PROTO_TCP, seg, seglen);
    if (r >= 0 && advance) {
        if (flags & 0x02) /* SYN counts as 1 */
            p->snd_nxt += 1;
        p->snd_nxt += plen;
        if (flags & 0x01) /* FIN */
            p->snd_nxt += 1;
    }
    return r;
}

static int tcp_output(struct tcp_pcb *p, uint8_t flags, const void *payload, uint32_t plen) {
    uint32_t seq = p->snd_nxt;
    int r = tcp_output_seq(p, flags, payload, plen, seq, 1);
    if (r >= 0)
        tcp_rtx_arm(p, flags, payload, plen, seq);
    return r;
}

/* Send buffered data while the window allows, one MSS at a time. */
static void tcp_send_pending(struct tcp_pcb *p) {
    for (;;) {
        uint32_t sent = p->snd_nxt - p->snd_una;
        if (sent >= p->snd_len) break; /* nothing unsent */
        uint32_t allow = tcp_allow(p);
        if (allow == 0) return;
        uint32_t n = p->snd_len - sent;
        if (n > TCP_MSS) n = TCP_MSS;
        if (n > allow) n = allow;
        if (tcp_output(p, 0x18 /* PSH+ACK */, p->snd_buf + sent, n) < 0)
            return;
    }
    /* Deferred close: once all buffered data is on the wire, the FIN
     * goes out (its sequence number must follow the data). If the
     * send fails, close_pending stays set and the FIN is retried on
     * the next flush. */
    if (p->close_pending && p->snd_nxt - p->snd_una >= p->snd_len) {
        int next = (p->state == TCP_ESTABLISHED) ? TCP_FIN_WAIT_1 :
                   (p->state == TCP_CLOSE_WAIT) ? TCP_LAST_ACK : -1;
        if (next > 0 && tcp_output(p, 0x11 /* FIN+ACK */, 0, 0) >= 0) {
            p->close_pending = 0;
            p->state = next;
        }
    }
}

/* Retransmit the tracked (oldest unacked) segment now: data comes
 * from the send buffer, SYN/FIN have no payload. Restarts the RTO
 * timer without backing it off (fast retransmit); the retransmitted
 * segment never yields an RTT sample (Karn). The timer is restarted
 * even if the send is skipped, so a stuck segment still counts
 * toward the give-up limit in tcp_tick. */
static void tcp_rtx_retransmit(struct tcp_pcb *p) {
    if (!p->rtx_pending) return;
    if (p->rtx_len > 0) {
        if (p->rtx_seq < p->snd_una ||
                p->rtx_seq + p->rtx_len > p->snd_una + p->snd_len) {
            /* No longer buffered: nothing to resend, but restart
             * the timer so tcp_tick still makes progress. */
            uint64_t now = timer_ticks();
            p->rtx_count++;
            p->rtx_sent_at = now;
            p->rtx_deadline = now + p->rto;
            return;
        }
        tcp_output_seq(p, (uint8_t)p->rtx_flags,
                       p->snd_buf + (p->rtx_seq - p->snd_una),
                       p->rtx_len, p->rtx_seq, 0);
    } else {
        tcp_output_seq(p, (uint8_t)p->rtx_flags, 0, 0, p->rtx_seq, 0);
    }
    uint64_t now = timer_ticks();
    p->rtx_count++;
    p->rtx_sent_at = now;
    p->rtx_deadline = now + p->rto;
}

int tcp_connect(uint32_t dst_ip, uint16_t dst_port) {
    int id = alloc_pcb();
    if (id < 0) return -1;
    struct tcp_pcb *p = &pcbs[id];
    p->used = 1;
    p->state = TCP_SYN_SENT;
    p->local_ip = netcfg_self();
    p->remote_ip = dst_ip;
    p->local_port = ephemeral++;
    if (ephemeral < 40000) ephemeral = 40000;
    p->remote_port = dst_port;
    tcp_pcb_reset(p);
    p->snd_nxt = 1000; /* ISS */
    p->snd_una = p->snd_nxt;
    p->rcv_nxt = 0;
    p->rx_len = 0;
    if (tcp_output(p, 0x02 /* SYN */, 0, 0) < 0) {
        p->used = 0;
        return -1;
    }
    journal_log(0, "tcp SYN sent");
    return id;
}

/* Receive data in any state where the peer may still send
 * (ESTABLISHED, FIN_WAIT_1/2, CLOSE_WAIT, CLOSING): in-order delivers
 * and drains the OOO queue, in-window out-of-order queues, duplicates
 * re-ACK, beyond-window drops. Always ACKs data segments. */
static void tcp_rx_data(struct tcp_pcb *p, uint32_t seq, const uint8_t *payload, uint32_t plen) {
    if (plen == 0) return;
    uint32_t wnd = tcp_rcv_wnd(p);
    if (seq + plen <= p->rcv_nxt) {
        /* Fully duplicate: re-ACK so the peer knows where we are. */
        tcp_output(p, 0x10, 0, 0);
    } else {
        if (seq < p->rcv_nxt) {
            /* Partial overlap: skip bytes already received. */
            uint32_t skip = p->rcv_nxt - seq;
            seq += skip;
            payload += skip;
            plen -= skip;
        }
        if (seq == p->rcv_nxt) {
            tcp_rx_deliver(p, payload, plen);
            tcp_ooo_drain(p);
            tcp_output(p, 0x10, 0, 0);
        } else if (seq < p->rcv_nxt + wnd) {
            /* Out of order but inside the window: queue the
             * in-window prefix. */
            uint32_t qlen = plen;
            if (seq + qlen > p->rcv_nxt + wnd)
                qlen = p->rcv_nxt + wnd - seq;
            tcp_ooo_queue(p, seq, payload, qlen);
            tcp_output(p, 0x10, 0, 0);
        } else {
            /* Beyond the window: drop, but ACK the current rcv_nxt
             * so the peer backs off. */
            tcp_output(p, 0x10, 0, 0);
        }
    }
}

int tcp_handle(const uint8_t *ip, uint32_t iplen, uint32_t src_ip, uint32_t dst_ip) {
    (void)dst_ip;
    uint32_t ihl = (ip[0] & 0xf) * 4;
    if (iplen < ihl + 20) return 0;
    const uint8_t *t = ip + ihl;
    uint16_t sport = ((uint16_t)t[0] << 8) | t[1];
    uint16_t dport = ((uint16_t)t[2] << 8) | t[3];
    uint32_t seq = ((uint32_t)t[4] << 24) | ((uint32_t)t[5] << 16) |
                   ((uint32_t)t[6] << 8) | t[7];
    uint32_t ack = ((uint32_t)t[8] << 24) | ((uint32_t)t[9] << 16) |
                   ((uint32_t)t[10] << 8) | t[11];
    uint8_t doff = (t[12] >> 4) * 4;
    uint8_t flags = t[13];
    if (doff < 20 || iplen < ihl + doff) return 0;
    uint32_t plen = iplen - ihl - doff;
    const uint8_t *payload = t + doff;

    for (int i = 0; i < TCP_MAX; i++) {
        struct tcp_pcb *p = &pcbs[i];
        if (!p->used) continue;
        if (p->local_port != dport) continue;
        /* A listening pcb has no remote yet: match on local port only. */
        if (p->state != TCP_LISTEN &&
                (p->remote_ip != src_ip || p->remote_port != sport))
            continue;

        /* The peer's advertised window rides in every segment. */
        p->snd_wnd = ((uint32_t)t[14] << 8) | t[15];

        if (p->state == TCP_LISTEN && (flags & 0x02)) {
            /* inbound SYN — create child PCB ESTABLISHED via SYN-ACK */
            int cid = -1;
            for (int j = 0; j < TCP_MAX; j++)
                if (!pcbs[j].used) { cid = j; break; }
            if (cid < 0) return 0;
            struct tcp_pcb *c = &pcbs[cid];
            c->used = 1;
            c->state = TCP_ESTABLISHED;
            c->local_ip = p->local_ip;
            c->remote_ip = src_ip;
            c->local_port = p->local_port;
            c->remote_port = sport;
            c->rcv_nxt = seq + 1;
            tcp_pcb_reset(c);
            c->snd_nxt = 2000;
            c->snd_una = c->snd_nxt;
            c->snd_wnd = ((uint32_t)t[14] << 8) | t[15];
            c->rx_len = 0;
            tcp_output(c, 0x12 /* SYN+ACK */, 0, 0);
            journal_log(0, "tcp accept SYN");
            /* mark listen pcb with pending accept via rx_len=0xFFFF sentinel? store child id in rx[0] */
            p->rx[0] = (uint8_t)cid;
            p->rx_len = 1;
            return 1;
        }
        if (p->state == TCP_SYN_SENT && (flags & 0x12) == 0x12) {
            /* SYN+ACK */
            if (flags & 0x10) tcp_on_ack(p, ack);
            p->rcv_nxt = seq + 1;
            p->snd_nxt = ack;
            tcp_output(p, 0x10 /* ACK */, 0, 0);
            p->state = TCP_ESTABLISHED;
            journal_log(0, "tcp ESTABLISHED");
            return 1;
        }
        if (p->state == TCP_ESTABLISHED) {
            if (flags & 0x10) tcp_on_ack(p, ack);
            /* The FIN consumes the sequence number just past the
             * data (seq + plen), not seq + 1. Save it before the
             * data path trims seq/plen. */
            uint32_t fin_seq = seq + plen;
            tcp_rx_data(p, seq, payload, plen);
            if (flags & 0x01 && fin_seq == p->rcv_nxt) {
                /* In-order FIN: passive close. ACK it and keep the
                 * pcb (CLOSE_WAIT) until the app closes. */
                p->rcv_nxt += 1;
                tcp_output(p, 0x10 /* ACK */, 0, 0);
                if (p->state == TCP_FIN_WAIT_1) {
                    /* Our FIN went out during this segment's ACK
                     * processing (deferred close): simultaneous
                     * close, not a passive one. */
                    if (p->snd_una == p->snd_nxt) {
                        p->state = TCP_TIME_WAIT;
                        p->tw_deadline = timer_ticks() + 2 * TCP_MSL_TICKS;
                    } else {
                        p->state = TCP_CLOSING;
                    }
                } else {
                    p->state = TCP_CLOSE_WAIT;
                    journal_log(0, "tcp CLOSE_WAIT");
                }
            }
            return 1;
        }
        if (p->state == TCP_FIN_WAIT_1) {
            if (flags & 0x10) tcp_on_ack(p, ack);
            uint32_t fin_seq = seq + plen;
            tcp_rx_data(p, seq, payload, plen);
            if ((flags & 0x01) && fin_seq == p->rcv_nxt) {
                /* Peer FIN too: simultaneous close. */
                p->rcv_nxt += 1;
                tcp_output(p, 0x10, 0, 0);
                if (p->snd_una == p->snd_nxt) {
                    /* Our FIN is acked as well: both sides done. */
                    p->state = TCP_TIME_WAIT;
                    p->tw_deadline = timer_ticks() + 2 * TCP_MSL_TICKS;
                    journal_log(0, "tcp TIME_WAIT");
                } else {
                    p->state = TCP_CLOSING;
                }
            } else if (p->snd_una == p->snd_nxt) {
                /* Our FIN acked, peer still sending. */
                p->state = TCP_FIN_WAIT_2;
            }
            return 1;
        }
        if (p->state == TCP_FIN_WAIT_2) {
            if (flags & 0x10) tcp_on_ack(p, ack);
            uint32_t fin_seq = seq + plen;
            tcp_rx_data(p, seq, payload, plen);
            if ((flags & 0x01) && fin_seq == p->rcv_nxt) {
                p->rcv_nxt += 1;
                tcp_output(p, 0x10, 0, 0);
                p->state = TCP_TIME_WAIT;
                p->tw_deadline = timer_ticks() + 2 * TCP_MSL_TICKS;
                journal_log(0, "tcp TIME_WAIT");
            }
            return 1;
        }
        if (p->state == TCP_CLOSING) {
            if (flags & 0x10) tcp_on_ack(p, ack);
            tcp_rx_data(p, seq, payload, plen);
            if (flags & 0x01) tcp_output(p, 0x10, 0, 0); /* FIN retransmit */
            if (p->snd_una == p->snd_nxt) {
                p->state = TCP_TIME_WAIT;
                p->tw_deadline = timer_ticks() + 2 * TCP_MSL_TICKS;
                journal_log(0, "tcp TIME_WAIT");
            }
            return 1;
        }
        if (p->state == TCP_TIME_WAIT) {
            if (flags & 0x01) {
                /* Peer retransmitted its FIN: re-ACK and restart 2MSL. */
                tcp_output(p, 0x10, 0, 0);
                p->tw_deadline = timer_ticks() + 2 * TCP_MSL_TICKS;
            }
            return 1;
        }
        if (p->state == TCP_CLOSE_WAIT) {
            if (flags & 0x10) tcp_on_ack(p, ack);
            tcp_rx_data(p, seq, payload, plen);
            if (flags & 0x01) tcp_output(p, 0x10, 0, 0); /* FIN retransmit */
            return 1;
        }
        if (p->state == TCP_LAST_ACK) {
            if (flags & 0x10) tcp_on_ack(p, ack);
            if (flags & 0x01) tcp_output(p, 0x10, 0, 0); /* FIN retransmit */
            if (p->snd_una == p->snd_nxt) {
                p->used = 0;
                p->state = TCP_CLOSED;
                journal_log(0, "tcp closed (LAST_ACK)");
            }
            return 1;
        }
    }
    return 0;
}

/* Buffer data for sending and flush what the window allows. Returns
 * bytes accepted into the send buffer (0 if it is full, -1 on error).
 * Accepted bytes go out as MSS-sized segments while
 * min(cwnd, snd_wnd) - in-flight allows; the rest waits for ACKs to
 * open the window. */
int tcp_send(int id, const void *data, uint32_t len) {
    if (id < 0 || id >= TCP_MAX || !pcbs[id].used) return -1;
    struct tcp_pcb *p = &pcbs[id];
    if (p->state != TCP_ESTABLISHED) return -1;
    uint32_t space = (uint32_t)sizeof(p->snd_buf) - p->snd_len;
    uint32_t n = len < space ? len : space;
    for (uint32_t i = 0; i < n; i++)
        p->snd_buf[p->snd_len + i] = ((const uint8_t *)data)[i];
    p->snd_len += n;
    tcp_send_pending(p);
    return (int)n;
}

int tcp_recv(int id, void *buf, uint32_t max) {
    if (id < 0 || id >= TCP_MAX || !pcbs[id].used) return -1;
    struct tcp_pcb *p = &pcbs[id];
    if (p->rx_len == 0) return 0;
    uint32_t n = p->rx_len < max ? p->rx_len : max;
    for (uint32_t i = 0; i < n; i++)
        ((uint8_t *)buf)[i] = p->rx[i];
    for (uint32_t i = n; i < p->rx_len; i++)
        p->rx[i - n] = p->rx[i];
    p->rx_len -= n;
    return (int)n;
}

int tcp_close(int id) {
    if (id < 0 || id >= TCP_MAX || !pcbs[id].used) return -1;
    struct tcp_pcb *p = &pcbs[id];
    if (p->state == TCP_ESTABLISHED || p->state == TCP_CLOSE_WAIT) {
        /* Ask for a FIN once all buffered data is on the wire (its
         * sequence number must follow the data). tcp_send_pending
         * sends it as soon as the window allows, moving the pcb to
         * FIN_WAIT_1 (active close) or LAST_ACK (passive close). */
        p->close_pending = 1;
        tcp_send_pending(p);
        return 0;
    }
    if (p->state == TCP_SYN_SENT || p->state == TCP_LISTEN) {
        /* Never established: just free the slot. */
        p->used = 0;
        p->state = TCP_CLOSED;
        return 0;
    }
    /* FIN_WAIT_1/2, CLOSING, TIME_WAIT, LAST_ACK: already closing. */
    return 0;
}

int tcp_state_of(int id) {
    if (id < 0 || id >= TCP_MAX || !pcbs[id].used) return TCP_CLOSED;
    return pcbs[id].state;
}

void tcp_tick(void) {
    uint64_t now = timer_ticks();
    for (int i = 0; i < TCP_MAX; i++) {
        struct tcp_pcb *p = &pcbs[i];
        if (!p->used) continue;
        if (p->state == TCP_TIME_WAIT) {
            if (now >= p->tw_deadline) {
                journal_log(0, "tcp TIME_WAIT expired");
                p->used = 0;
                p->state = TCP_CLOSED;
            }
            continue;
        }
        if (!p->rtx_pending) continue;
        if (now < p->rtx_deadline) continue;
        if (p->rtx_count >= TCP_RTX_MAX) {
            /* Peer is gone: reset and drop the connection. */
            journal_log(0, "tcp RTO give up");
            tcp_output(p, 0x04 /* RST */, 0, 0);
            p->used = 0;
            p->state = TCP_CLOSED;
            p->rtx_pending = 0;
            continue;
        }
        /* Timeout: congestion signal (halve threshold, back to one
         * MSS, leave fast recovery), exponential backoff, resend.
         * Karn: a retransmitted segment never yields an RTT sample. */
        tcp_on_timeout(p);
        p->rto = p->rto * 2 > TCP_RTO_MAX ? TCP_RTO_MAX : p->rto * 2;
        tcp_rtx_retransmit(p);
        journal_log(0, "tcp retransmit");
    }
}

void tcp_report(void) {
    console_write("tcp: pcbs\n");
    for (int i = 0; i < TCP_MAX; i++) {
        if (!pcbs[i].used) continue;
        console_write("  #");
        console_write_dec((uint64_t)i);
        console_write(" st=");
        console_write_dec((uint64_t)pcbs[i].state);
        console_write(" rx=");
        console_write_dec(pcbs[i].rx_len);
        console_write(" una=");
        console_write_dec(pcbs[i].snd_una);
        console_write(" rto=");
        console_write_dec(pcbs[i].rto);
        console_write(" rtx=");
        console_write_dec((uint64_t)pcbs[i].rtx_pending);
        console_write(" cwnd=");
        console_write_dec(pcbs[i].cwnd);
        console_write(" ssth=");
        console_write_dec(pcbs[i].ssthresh);
        console_write("\n");
    }
}


int tcp_listen(uint16_t port) {
    int id = alloc_pcb();
    if (id < 0) return -1;
    struct tcp_pcb *p = &pcbs[id];
    p->used = 1;
    p->state = TCP_LISTEN;
    p->local_ip = netcfg_self();
    p->remote_ip = 0;
    p->local_port = port;
    p->remote_port = 0;
    tcp_pcb_reset(p);
    p->snd_nxt = 0;
    p->rcv_nxt = 0;
    p->rx_len = 0;
    journal_log(0, "tcp LISTEN");
    return id;
}

int tcp_accept(int listen_id) {
    if (listen_id < 0 || listen_id >= TCP_MAX || !pcbs[listen_id].used)
        return -1;
    struct tcp_pcb *p = &pcbs[listen_id];
    if (p->state != TCP_LISTEN) return -1;
    if (p->rx_len < 1) {
        net_poll_stack(16);
        if (p->rx_len < 1) return -1;
    }
    int cid = (int)p->rx[0];
    p->rx_len = 0;
    if (cid < 0 || cid >= TCP_MAX || !pcbs[cid].used) return -1;
    return cid;
}
