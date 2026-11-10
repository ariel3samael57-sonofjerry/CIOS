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

void tcp_init(void) {
    for (int i = 0; i < TCP_MAX; i++) {
        pcbs[i].used = 0;
        pcbs[i].state = TCP_CLOSED;
        pcbs[i].rx_len = 0;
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

static int tcp_output(struct tcp_pcb *p, uint8_t flags, const void *payload, uint32_t plen) {
    uint8_t seg[20 + 1400];
    uint32_t seglen = 20 + plen;
    if (seglen > sizeof(seg)) return -1;
    uint16_t sport = p->local_port;
    uint16_t dport = p->remote_port;
    seg[0] = (sport >> 8) & 0xff; seg[1] = sport & 0xff;
    seg[2] = (dport >> 8) & 0xff; seg[3] = dport & 0xff;
    uint32_t seq = p->snd_nxt;
    seg[4] = (seq >> 24) & 0xff; seg[5] = (seq >> 16) & 0xff;
    seg[6] = (seq >> 8) & 0xff;  seg[7] = seq & 0xff;
    uint32_t ack = p->rcv_nxt;
    seg[8] = (ack >> 24) & 0xff; seg[9] = (ack >> 16) & 0xff;
    seg[10] = (ack >> 8) & 0xff; seg[11] = ack & 0xff;
    seg[12] = (5 << 4); /* data offset 5 dwords */
    seg[13] = flags;
    seg[14] = 0x10; seg[15] = 0x00; /* window 4096 */
    seg[16] = 0; seg[17] = 0; /* checksum */
    seg[18] = 0; seg[19] = 0; /* urg */
    for (uint32_t i = 0; i < plen; i++)
        seg[20 + i] = ((const uint8_t *)payload)[i];
    uint32_t self = netcfg_self();
    uint16_t csum = tcp_checksum(self, p->remote_ip, seg, seglen);
    seg[16] = (csum >> 8) & 0xff;
    seg[17] = csum & 0xff;
    int r = ipv4_send(p->remote_ip, IP_PROTO_TCP, seg, seglen);
    if (r >= 0) {
        if (flags & 0x02) /* SYN counts as 1 */
            p->snd_nxt += 1;
        p->snd_nxt += plen;
        if (flags & 0x01) /* FIN */
            p->snd_nxt += 1;
    }
    return r;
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
    p->snd_nxt = 1000; /* ISS */
    p->rcv_nxt = 0;
    p->rx_len = 0;
    if (tcp_output(p, 0x02 /* SYN */, 0, 0) < 0) {
        p->used = 0;
        return -1;
    }
    journal_log(0, "tcp SYN sent");
    return id;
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
        if (p->local_port != dport || p->remote_ip != src_ip || p->remote_port != sport)
            continue;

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
            c->snd_nxt = 2000;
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
            p->rcv_nxt = seq + 1;
            p->snd_nxt = ack;
            tcp_output(p, 0x10 /* ACK */, 0, 0);
            p->state = TCP_ESTABLISHED;
            journal_log(0, "tcp ESTABLISHED");
            return 1;
        }
        if (p->state == TCP_ESTABLISHED) {
            if (plen > 0) {
                uint32_t copy = plen;
                if (copy > sizeof(p->rx) - p->rx_len)
                    copy = sizeof(p->rx) - p->rx_len;
                for (uint32_t j = 0; j < copy; j++)
                    p->rx[p->rx_len + j] = payload[j];
                p->rx_len += copy;
                p->rcv_nxt = seq + plen;
                tcp_output(p, 0x10, 0, 0);
            }
            if (flags & 0x01) {
                p->rcv_nxt = seq + 1;
                tcp_output(p, 0x11 /* FIN+ACK */, 0, 0);
                p->state = TCP_CLOSED;
                p->used = 0;
            }
            return 1;
        }
    }
    return 0;
}

int tcp_send(int id, const void *data, uint32_t len) {
    if (id < 0 || id >= TCP_MAX || !pcbs[id].used) return -1;
    if (pcbs[id].state != TCP_ESTABLISHED) return -1;
    if (len > 1400) len = 1400;
    return tcp_output(&pcbs[id], 0x18 /* PSH+ACK */, data, len) < 0 ? -1 : (int)len;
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
    if (pcbs[id].state == TCP_ESTABLISHED)
        tcp_output(&pcbs[id], 0x11, 0, 0);
    pcbs[id].used = 0;
    pcbs[id].state = TCP_CLOSED;
    return 0;
}

int tcp_state_of(int id) {
    if (id < 0 || id >= TCP_MAX || !pcbs[id].used) return TCP_CLOSED;
    return pcbs[id].state;
}

void tcp_tick(void) {
    /* reserved for retransmit timers */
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
