#ifndef E1000E_H
#define E1000E_H
#define RX_RING_SIZE 256
struct e1000e_rx_desc { unsigned long long addr; unsigned short length; unsigned short checksum; unsigned char status; unsigned char errors; unsigned short special; };
struct e1000e_tx_desc { unsigned long long addr; unsigned short length; unsigned char cso; unsigned char cmd; unsigned char status; unsigned char css; unsigned short special; };
#define RDBAL 0x2800
#endif
