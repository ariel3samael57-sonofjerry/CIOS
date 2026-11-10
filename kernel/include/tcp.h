#pragma once
#include <stdint.h>

#define IP_PROTO_TCP 6

enum tcp_state {
    TCP_CLOSED = 0,
    TCP_SYN_SENT,
    TCP_LISTEN,
    TCP_ESTABLISHED,
    TCP_FIN_WAIT
};

struct tcp_pcb {
    int used;
    int state;
    uint32_t local_ip, remote_ip;
    uint16_t local_port, remote_port;
    uint32_t snd_nxt, rcv_nxt;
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
