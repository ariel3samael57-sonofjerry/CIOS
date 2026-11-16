#pragma once
/*
 * Host-testable ENA descriptor and queue logic.
 * Layout follows the public ENA admin and Ethernet I/O descriptor formats
 * (64-byte admin entries, 16-byte TX/RX descriptors). No MMIO.
 */
#include <stdint.h>

#define ENA_AQ_ENTRY_SIZE 64
#define ENA_ACQ_ENTRY_SIZE 64
#define ENA_TX_DESC_SIZE 16
#define ENA_RX_DESC_SIZE 16
#define ENA_TX_CDESC_SIZE 8
#define ENA_RX_CDESC_SIZE 16

#define ENA_ADMIN_CREATE_SQ 1
#define ENA_ADMIN_CREATE_CQ 3
#define ENA_ADMIN_GET_FEATURE 8
#define ENA_ADMIN_SET_FEATURE 9

#define ENA_FEAT_DEVICE_ATTRIBUTES 1
#define ENA_FEAT_SELECT_CURRENT 0x1

#define ENA_SQ_DIR_TX 1
#define ENA_SQ_DIR_RX 2
#define ENA_PLACEMENT_HOST 1
#define ENA_CQ_ENTRY_WORDS 4 /* 16-byte completion */

#define ENA_PHASE_BIT 1u
#define ENA_Q_DEPTH 8
/* Phase lives in byte 3 bit 0 of admin, TX, and RX submission descriptors. */
#define ENA_DESC_PHASE_BIT 24u

enum {
    ENA_AQ_OFF_CMD_ID = 0,
    ENA_AQ_OFF_OPCODE = 2,
    ENA_AQ_OFF_FLAGS = 3,
    ENA_AQ_OFF_SQ_IDENTITY = 4,
    ENA_AQ_OFF_SQ_CAPS2 = 6,
    ENA_AQ_OFF_SQ_CAPS3 = 7,
    ENA_AQ_OFF_SQ_CQ_IDX = 8,
    ENA_AQ_OFF_SQ_DEPTH = 10,
    ENA_AQ_OFF_SQ_BA = 12,
    ENA_AQ_OFF_CQ_CAPS1 = 4,
    ENA_AQ_OFF_CQ_CAPS2 = 5,
    ENA_AQ_OFF_CQ_DEPTH = 6,
    ENA_AQ_OFF_CQ_BA = 12,
    /* common(4) + control buffer(12) + flags(1) */
    ENA_AQ_OFF_FEAT_FLAGS = 16,
    ENA_AQ_OFF_FEAT_ID = 17
};

enum {
    ENA_ACQ_OFF_CMD_ID = 0,
    ENA_ACQ_OFF_STATUS = 2,
    ENA_ACQ_OFF_FLAGS = 3,
    ENA_ACQ_OFF_SQ_HEAD = 6,
    /* device attributes sit in the response union, 8 bytes past the header */
    ENA_ACQ_OFF_ATTR = 8,
    ENA_ATTR_OFF_MAC = 24,
    ENA_ATTR_OFF_MTU = 32
};

struct ena_ring {
    uint8_t *sq;
    uint8_t *cq;
    uint16_t depth;     /* power of two */
    uint16_t sq_stride;
    uint16_t cq_stride;
    uint16_t tail;      /* next SQ slot to write; doorbell value is tail & (depth-1) */
    uint16_t head;      /* next CQ slot to read */
    uint16_t posted;    /* SQ entries not yet completed */
    uint8_t sq_phase;   /* stamped into the next submission */
    uint8_t cq_phase;   /* expected on the next completion */
    uint16_t next_id;
};

void ena_ring_init(struct ena_ring *q, uint8_t *sq, uint8_t *cq,
                   uint16_t depth, uint16_t sq_stride, uint16_t cq_stride);

/* Bytes still free for a new descriptor. One slot is left empty. */
uint16_t ena_ring_space(const struct ena_ring *q);

/* Stamp phase into an already-filled SQ slot and advance the tail.
 * Returns the doorbell index (tail masked to the ring). */
uint16_t ena_ring_doorbell(struct ena_ring *q, uint8_t *sq_slot, unsigned phase_bit);

/* 1 if the CQ slot at head carries the expected phase. */
int ena_ring_cq_ready(const struct ena_ring *q, unsigned phase_bit);

/* Consume one CQ entry. phase_bit is the bit number inside the phase byte
 * (admin uses flags bit 0; RX completion uses status bit 24, passed as a
 * separate helper). For admin and TX completions phase lives in a byte. */
void ena_ring_cq_advance(struct ena_ring *q);

void ena_aq_get_feature(uint8_t slot[ENA_AQ_ENTRY_SIZE], uint16_t cmd_id,
                        uint8_t phase, uint8_t feature_id);

void ena_aq_create_cq(uint8_t slot[ENA_AQ_ENTRY_SIZE], uint16_t cmd_id,
                      uint8_t phase, uint16_t depth, uint64_t base);

void ena_aq_create_sq(uint8_t slot[ENA_AQ_ENTRY_SIZE], uint16_t cmd_id,
                      uint8_t phase, uint8_t direction, uint16_t cq_idx,
                      uint16_t depth, uint64_t base);

void ena_tx_desc(uint8_t desc[ENA_TX_DESC_SIZE], uint16_t req_id, uint8_t phase,
                 uint64_t addr, uint16_t len);

void ena_rx_desc(uint8_t desc[ENA_RX_DESC_SIZE], uint16_t req_id, uint8_t phase,
                 uint64_t addr, uint16_t len);

uint16_t ena_acq_cmd_id(const uint8_t cqe[ENA_ACQ_ENTRY_SIZE]);
uint8_t ena_acq_status(const uint8_t cqe[ENA_ACQ_ENTRY_SIZE]);
int ena_acq_phase(const uint8_t cqe[ENA_ACQ_ENTRY_SIZE]);
void ena_acq_set_completion(uint8_t cqe[ENA_ACQ_ENTRY_SIZE], uint16_t cmd_id,
                            uint8_t status, uint8_t phase);

void ena_attr_read_mac(const uint8_t cqe[ENA_ACQ_ENTRY_SIZE], uint8_t mac[6]);
uint32_t ena_attr_read_mtu(const uint8_t cqe[ENA_ACQ_ENTRY_SIZE]);

int ena_tx_cdesc_phase(const uint8_t cdesc[ENA_TX_CDESC_SIZE]);
uint16_t ena_tx_cdesc_req_id(const uint8_t cdesc[ENA_TX_CDESC_SIZE]);
void ena_tx_cdesc_set(uint8_t cdesc[ENA_TX_CDESC_SIZE], uint16_t req_id, uint8_t phase);

int ena_rx_cdesc_phase(const uint8_t cdesc[ENA_RX_CDESC_SIZE]);
uint16_t ena_rx_cdesc_length(const uint8_t cdesc[ENA_RX_CDESC_SIZE]);
uint16_t ena_rx_cdesc_req_id(const uint8_t cdesc[ENA_RX_CDESC_SIZE]);
void ena_rx_cdesc_set(uint8_t cdesc[ENA_RX_CDESC_SIZE], uint16_t req_id,
                      uint16_t length, uint8_t phase);

/* Doorbell index written to the SQ tail register. */
uint16_t ena_ring_db(const struct ena_ring *q);
