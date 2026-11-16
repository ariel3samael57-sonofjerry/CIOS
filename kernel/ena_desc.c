#include "include/ena_desc.h"

static void z(uint8_t *p, unsigned n) {
    for (unsigned i = 0; i < n; i++) p[i] = 0;
}

static void put16(uint8_t *p, uint16_t v) {
    p[0] = (uint8_t)v;
    p[1] = (uint8_t)(v >> 8);
}

static uint16_t get16(const uint8_t *p) {
    return (uint16_t)p[0] | ((uint16_t)p[1] << 8);
}

static void put32(uint8_t *p, uint32_t v) {
    p[0] = (uint8_t)v;
    p[1] = (uint8_t)(v >> 8);
    p[2] = (uint8_t)(v >> 16);
    p[3] = (uint8_t)(v >> 24);
}

static uint32_t get32(const uint8_t *p) {
    return (uint32_t)p[0] | ((uint32_t)p[1] << 8) |
           ((uint32_t)p[2] << 16) | ((uint32_t)p[3] << 24);
}

static void put_addr(uint8_t *p, uint64_t addr) {
    put32(p, (uint32_t)addr);
    put16(p + 4, (uint16_t)(addr >> 32));
    put16(p + 6, 0);
}

void ena_ring_init(struct ena_ring *q, uint8_t *sq, uint8_t *cq,
                   uint16_t depth, uint16_t sq_stride, uint16_t cq_stride) {
    q->sq = sq;
    q->cq = cq;
    q->depth = depth;
    q->sq_stride = sq_stride;
    q->cq_stride = cq_stride;
    q->tail = 0;
    q->head = 0;
    q->posted = 0;
    q->sq_phase = 1;
    q->cq_phase = 1;
    q->next_id = 1;
    if (sq) z(sq, (unsigned)depth * sq_stride);
    if (cq) z(cq, (unsigned)depth * cq_stride);
}

uint16_t ena_ring_space(const struct ena_ring *q) {
    if (q->posted + 1 >= q->depth) return 0;
    return (uint16_t)(q->depth - 1 - q->posted);
}

uint16_t ena_ring_db(const struct ena_ring *q) {
    return (uint16_t)(q->tail & (q->depth - 1));
}

uint16_t ena_ring_doorbell(struct ena_ring *q, uint8_t *sq_slot, unsigned phase_bit) {
    unsigned byte = phase_bit / 8;
    unsigned bit = phase_bit % 8;
    if (q->sq_phase)
        sq_slot[byte] = (uint8_t)(sq_slot[byte] | (uint8_t)(1u << bit));
    else
        sq_slot[byte] = (uint8_t)(sq_slot[byte] & (uint8_t)~(1u << bit));
    q->tail++;
    q->posted++;
    if ((q->tail & (q->depth - 1)) == 0)
        q->sq_phase ^= 1;
    return ena_ring_db(q);
}

int ena_ring_cq_ready(const struct ena_ring *q, unsigned phase_bit) {
    const uint8_t *cqe = q->cq + (q->head & (q->depth - 1)) * q->cq_stride;
    unsigned byte = phase_bit / 8;
    unsigned bit = phase_bit % 8;
    uint8_t got = (cqe[byte] >> bit) & 1u;
    return got == q->cq_phase;
}

void ena_ring_cq_advance(struct ena_ring *q) {
    q->head++;
    if (q->posted) q->posted--;
    if ((q->head & (q->depth - 1)) == 0)
        q->cq_phase ^= 1;
}

static void aq_common(uint8_t slot[ENA_AQ_ENTRY_SIZE], uint16_t cmd_id, uint8_t opcode) {
    z(slot, ENA_AQ_ENTRY_SIZE);
    put16(slot + ENA_AQ_OFF_CMD_ID, (uint16_t)(cmd_id & 0x0fff));
    slot[ENA_AQ_OFF_OPCODE] = opcode;
}

void ena_aq_get_feature(uint8_t slot[ENA_AQ_ENTRY_SIZE], uint16_t cmd_id,
                        uint8_t phase, uint8_t feature_id) {
    aq_common(slot, cmd_id, ENA_ADMIN_GET_FEATURE);
    slot[ENA_AQ_OFF_FLAGS] = phase ? ENA_PHASE_BIT : 0;
    slot[ENA_AQ_OFF_FEAT_FLAGS] = ENA_FEAT_SELECT_CURRENT;
    slot[ENA_AQ_OFF_FEAT_ID] = feature_id;
}

void ena_aq_create_cq(uint8_t slot[ENA_AQ_ENTRY_SIZE], uint16_t cmd_id,
                      uint8_t phase, uint16_t depth, uint64_t base) {
    aq_common(slot, cmd_id, ENA_ADMIN_CREATE_CQ);
    slot[ENA_AQ_OFF_FLAGS] = phase ? ENA_PHASE_BIT : 0;
    slot[ENA_AQ_OFF_CQ_CAPS1] = 0; /* polling, not interrupt mode */
    slot[ENA_AQ_OFF_CQ_CAPS2] = ENA_CQ_ENTRY_WORDS;
    put16(slot + ENA_AQ_OFF_CQ_DEPTH, depth);
    put_addr(slot + ENA_AQ_OFF_CQ_BA, base);
}

void ena_aq_create_sq(uint8_t slot[ENA_AQ_ENTRY_SIZE], uint16_t cmd_id,
                      uint8_t phase, uint8_t direction, uint16_t cq_idx,
                      uint16_t depth, uint64_t base) {
    aq_common(slot, cmd_id, ENA_ADMIN_CREATE_SQ);
    slot[ENA_AQ_OFF_FLAGS] = phase ? ENA_PHASE_BIT : 0;
    slot[ENA_AQ_OFF_SQ_IDENTITY] = (uint8_t)((direction & 7u) << 5);
    /* host memory placement, a completion per descriptor, contiguous ring */
    slot[ENA_AQ_OFF_SQ_CAPS2] = ENA_PLACEMENT_HOST;
    slot[ENA_AQ_OFF_SQ_CAPS3] = 1;
    put16(slot + ENA_AQ_OFF_SQ_CQ_IDX, cq_idx);
    put16(slot + ENA_AQ_OFF_SQ_DEPTH, depth);
    put_addr(slot + ENA_AQ_OFF_SQ_BA, base);
}

void ena_tx_desc(uint8_t desc[ENA_TX_DESC_SIZE], uint16_t req_id, uint8_t phase,
                 uint64_t addr, uint16_t len) {
    uint32_t len_ctrl = len & 0xffffu;
    len_ctrl |= ((uint32_t)(req_id >> 10) & 0x3fu) << 16;
    if (phase) len_ctrl |= 1u << 24;
    len_ctrl |= 1u << 26; /* first */
    len_ctrl |= 1u << 27; /* last */
    len_ctrl |= 1u << 28; /* comp_req */
    uint32_t meta = ((uint32_t)req_id & 0x3ffu) << 22;
    z(desc, ENA_TX_DESC_SIZE);
    put32(desc, len_ctrl);
    put32(desc + 4, meta);
    put32(desc + 8, (uint32_t)addr);
    put32(desc + 12, (uint32_t)((addr >> 32) & 0xffffu));
}

void ena_rx_desc(uint8_t desc[ENA_RX_DESC_SIZE], uint16_t req_id, uint8_t phase,
                 uint64_t addr, uint16_t len) {
    z(desc, ENA_RX_DESC_SIZE);
    put16(desc, len);
    desc[3] = (uint8_t)((phase ? 1u : 0u) | (1u << 2) | (1u << 3) | (1u << 4));
    put16(desc + 4, req_id);
    put32(desc + 8, (uint32_t)addr);
    put16(desc + 12, (uint16_t)(addr >> 32));
}

uint16_t ena_acq_cmd_id(const uint8_t cqe[ENA_ACQ_ENTRY_SIZE]) {
    return (uint16_t)(get16(cqe + ENA_ACQ_OFF_CMD_ID) & 0x0fff);
}

uint8_t ena_acq_status(const uint8_t cqe[ENA_ACQ_ENTRY_SIZE]) {
    return cqe[ENA_ACQ_OFF_STATUS];
}

int ena_acq_phase(const uint8_t cqe[ENA_ACQ_ENTRY_SIZE]) {
    return (cqe[ENA_ACQ_OFF_FLAGS] & ENA_PHASE_BIT) ? 1 : 0;
}

void ena_acq_set_completion(uint8_t cqe[ENA_ACQ_ENTRY_SIZE], uint16_t cmd_id,
                            uint8_t status, uint8_t phase) {
    z(cqe, ENA_ACQ_ENTRY_SIZE);
    put16(cqe + ENA_ACQ_OFF_CMD_ID, (uint16_t)(cmd_id & 0x0fff));
    cqe[ENA_ACQ_OFF_STATUS] = status;
    cqe[ENA_ACQ_OFF_FLAGS] = phase ? ENA_PHASE_BIT : 0;
}

void ena_attr_read_mac(const uint8_t cqe[ENA_ACQ_ENTRY_SIZE], uint8_t mac[6]) {
    const uint8_t *m = cqe + ENA_ACQ_OFF_ATTR + ENA_ATTR_OFF_MAC;
    for (int i = 0; i < 6; i++) mac[i] = m[i];
}

uint32_t ena_attr_read_mtu(const uint8_t cqe[ENA_ACQ_ENTRY_SIZE]) {
    return get32(cqe + ENA_ACQ_OFF_ATTR + ENA_ATTR_OFF_MTU);
}

int ena_tx_cdesc_phase(const uint8_t cdesc[ENA_TX_CDESC_SIZE]) {
    return cdesc[3] & 1;
}

uint16_t ena_tx_cdesc_req_id(const uint8_t cdesc[ENA_TX_CDESC_SIZE]) {
    return get16(cdesc);
}

void ena_tx_cdesc_set(uint8_t cdesc[ENA_TX_CDESC_SIZE], uint16_t req_id, uint8_t phase) {
    z(cdesc, ENA_TX_CDESC_SIZE);
    put16(cdesc, req_id);
    cdesc[3] = phase ? 1 : 0;
}

int ena_rx_cdesc_phase(const uint8_t cdesc[ENA_RX_CDESC_SIZE]) {
    uint32_t status = get32(cdesc);
    return (status >> 24) & 1;
}

uint16_t ena_rx_cdesc_length(const uint8_t cdesc[ENA_RX_CDESC_SIZE]) {
    return get16(cdesc + 4);
}

uint16_t ena_rx_cdesc_req_id(const uint8_t cdesc[ENA_RX_CDESC_SIZE]) {
    return get16(cdesc + 6);
}

void ena_rx_cdesc_set(uint8_t cdesc[ENA_RX_CDESC_SIZE], uint16_t req_id,
                      uint16_t length, uint8_t phase) {
    z(cdesc, ENA_RX_CDESC_SIZE);
    uint32_t status = phase ? (1u << 24) : 0;
    status |= 1u << 26; /* first */
    status |= 1u << 27; /* last */
    status |= 1u << 30; /* buffer descriptor */
    put32(cdesc, status);
    put16(cdesc + 4, length);
    put16(cdesc + 6, req_id);
}
