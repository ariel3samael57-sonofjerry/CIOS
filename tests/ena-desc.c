/* Host checks for the ENA descriptor and queue logic. No device, no QEMU. */
#include "ena_desc.h"
#include <stdio.h>
#include <string.h>

static int fails;

static void expect(int cond, const char *msg) {
    if (!cond) {
        fprintf(stderr, "FAIL %s\n", msg);
        fails++;
    }
}

static void test_get_feature(void) {
    uint8_t slot[ENA_AQ_ENTRY_SIZE];
    ena_aq_get_feature(slot, 0x0abc, 1, ENA_FEAT_DEVICE_ATTRIBUTES);
    expect(slot[ENA_AQ_OFF_OPCODE] == ENA_ADMIN_GET_FEATURE, "get-feature opcode");
    expect(slot[ENA_AQ_OFF_CMD_ID] == 0xbc && slot[1] == 0x0a, "command id");
    expect(slot[ENA_AQ_OFF_FLAGS] == ENA_PHASE_BIT, "phase set");
    expect(slot[ENA_AQ_OFF_FEAT_FLAGS] == ENA_FEAT_SELECT_CURRENT, "select current");
    expect(slot[ENA_AQ_OFF_FEAT_ID] == ENA_FEAT_DEVICE_ATTRIBUTES, "device attributes id");
    ena_aq_get_feature(slot, 1, 0, ENA_FEAT_DEVICE_ATTRIBUTES);
    expect(slot[ENA_AQ_OFF_FLAGS] == 0, "phase clear");
}

static void test_create_queues(void) {
    uint8_t slot[ENA_AQ_ENTRY_SIZE];
    uint64_t base = 0x123456789abcULL;
    ena_aq_create_cq(slot, 7, 1, ENA_Q_DEPTH, base);
    expect(slot[ENA_AQ_OFF_OPCODE] == ENA_ADMIN_CREATE_CQ, "create cq opcode");
    expect(slot[ENA_AQ_OFF_CQ_CAPS1] == 0, "cq polling");
    expect(slot[ENA_AQ_OFF_CQ_CAPS2] == ENA_CQ_ENTRY_WORDS, "cq entry words");
    expect(slot[ENA_AQ_OFF_CQ_DEPTH] == ENA_Q_DEPTH && slot[ENA_AQ_OFF_CQ_DEPTH + 1] == 0,
           "cq depth");
    expect(slot[ENA_AQ_OFF_CQ_BA] == 0xbc && slot[ENA_AQ_OFF_CQ_BA + 1] == 0x9a &&
               slot[ENA_AQ_OFF_CQ_BA + 2] == 0x78 && slot[ENA_AQ_OFF_CQ_BA + 3] == 0x56,
           "cq addr lo");
    expect(slot[ENA_AQ_OFF_CQ_BA + 4] == 0x34 && slot[ENA_AQ_OFF_CQ_BA + 5] == 0x12,
           "cq addr hi");

    ena_aq_create_sq(slot, 8, 1, ENA_SQ_DIR_TX, 3, ENA_Q_DEPTH, base);
    expect(slot[ENA_AQ_OFF_OPCODE] == ENA_ADMIN_CREATE_SQ, "create sq opcode");
    expect(slot[ENA_AQ_OFF_SQ_IDENTITY] == (ENA_SQ_DIR_TX << 5), "tx direction");
    expect(slot[ENA_AQ_OFF_SQ_CAPS2] == ENA_PLACEMENT_HOST, "host placement");
    expect(slot[ENA_AQ_OFF_SQ_CAPS3] == 1, "contiguous");
    expect(slot[ENA_AQ_OFF_SQ_CQ_IDX] == 3, "cq index");
    ena_aq_create_sq(slot, 9, 1, ENA_SQ_DIR_RX, 4, ENA_Q_DEPTH, base);
    expect(slot[ENA_AQ_OFF_SQ_IDENTITY] == (ENA_SQ_DIR_RX << 5), "rx direction");
}

static void test_tx_rx_desc(void) {
    uint8_t d[16];
    uint64_t addr = 0xabcde1234ULL;
    ena_tx_desc(d, 0x1555, 1, addr, 60);
    uint32_t len_ctrl = (uint32_t)d[0] | ((uint32_t)d[1] << 8) |
                        ((uint32_t)d[2] << 16) | ((uint32_t)d[3] << 24);
    expect((len_ctrl & 0xffff) == 60, "tx length");
    expect((len_ctrl >> 24) & 1, "tx phase");
    expect((len_ctrl >> 26) & 1, "tx first");
    expect((len_ctrl >> 27) & 1, "tx last");
    expect((len_ctrl >> 28) & 1, "tx comp_req");
    expect(((len_ctrl >> 16) & 0x3f) == (0x1555 >> 10), "tx req hi");
    uint32_t meta = (uint32_t)d[4] | ((uint32_t)d[5] << 8) |
                    ((uint32_t)d[6] << 16) | ((uint32_t)d[7] << 24);
    expect(((meta >> 22) & 0x3ff) == (0x1555 & 0x3ff), "tx req lo");
    expect(d[8] == 0x34 && d[9] == 0x12 && d[10] == 0xde && d[11] == 0xbc, "tx addr lo");
    expect(d[12] == 0x0a && d[13] == 0x00, "tx addr hi");

    ena_rx_desc(d, 3, 1, addr, 2048);
    expect(d[0] == 0x00 && d[1] == 0x08, "rx length");
    expect(d[3] & 1, "rx phase");
    expect((d[3] >> 2) & 1, "rx first");
    expect((d[3] >> 3) & 1, "rx last");
    expect(d[4] == 3 && d[5] == 0, "rx req id");
}

static void test_ring_and_completion(void) {
    uint8_t sq[ENA_Q_DEPTH * ENA_AQ_ENTRY_SIZE];
    uint8_t cq[ENA_Q_DEPTH * ENA_ACQ_ENTRY_SIZE];
    struct ena_ring q;
    ena_ring_init(&q, sq, cq, ENA_Q_DEPTH, ENA_AQ_ENTRY_SIZE, ENA_ACQ_ENTRY_SIZE);
    expect(ena_ring_space(&q) == ENA_Q_DEPTH - 1, "initial space");

    uint16_t ids[ENA_Q_DEPTH];
    int n = 0;
    while (ena_ring_space(&q)) {
        uint16_t idx = (uint16_t)(q.tail & (q.depth - 1));
        uint8_t *slot = sq + idx * ENA_AQ_ENTRY_SIZE;
        uint8_t phase = q.sq_phase;
        uint16_t id = q.next_id++;
        ena_aq_get_feature(slot, id, phase, ENA_FEAT_DEVICE_ATTRIBUTES);
        uint16_t db = ena_ring_doorbell(&q, slot, ENA_DESC_PHASE_BIT);
        expect(db == (uint16_t)(q.tail & (q.depth - 1)), "doorbell is masked tail");
        expect((slot[ENA_AQ_OFF_FLAGS] & 1) == phase, "stamped phase");
        ids[n++] = id;
    }
    expect(n == ENA_Q_DEPTH - 1, "filled all but one slot");
    expect(q.sq_phase == 1, "sq phase holds until the tail wraps");
    expect(ena_ring_space(&q) == 0, "queue full");

    for (int i = 0; i < n; i++) {
        uint16_t cidx = (uint16_t)((q.head + (uint16_t)i) & (q.depth - 1));
        /* Completions posted before the head wraps still use phase 1. */
        uint8_t *cqe = cq + cidx * ENA_ACQ_ENTRY_SIZE;
        ena_acq_set_completion(cqe, ids[i], 0, 1);
        cqe[ENA_ACQ_OFF_ATTR + ENA_ATTR_OFF_MAC + 0] = 0x06;
        cqe[ENA_ACQ_OFF_ATTR + ENA_ATTR_OFF_MAC + 1] = 0x11;
        cqe[ENA_ACQ_OFF_ATTR + ENA_ATTR_OFF_MAC + 2] = 0x22;
        cqe[ENA_ACQ_OFF_ATTR + ENA_ATTR_OFF_MAC + 3] = 0x33;
        cqe[ENA_ACQ_OFF_ATTR + ENA_ATTR_OFF_MAC + 4] = 0x44;
        cqe[ENA_ACQ_OFF_ATTR + ENA_ATTR_OFF_MAC + 5] = 0x55;
        cqe[ENA_ACQ_OFF_ATTR + ENA_ATTR_OFF_MTU] = 1500 & 0xff;
        cqe[ENA_ACQ_OFF_ATTR + ENA_ATTR_OFF_MTU + 1] = (1500 >> 8) & 0xff;
    }
    expect(ena_ring_cq_ready(&q, ENA_DESC_PHASE_BIT), "first completion ready");
    uint8_t mac[6];
    ena_attr_read_mac(cq + (q.head & (q.depth - 1)) * ENA_ACQ_ENTRY_SIZE, mac);
    expect(mac[0] == 0x06 && mac[5] == 0x55, "mac from device attributes");
    expect(ena_attr_read_mtu(cq + (q.head & (q.depth - 1)) * ENA_ACQ_ENTRY_SIZE) == 1500,
           "mtu");
    expect(ena_acq_status(cq) == 0, "admin status success");
    expect(ena_acq_cmd_id(cq) == ids[0], "completion command id");

    for (int i = 0; i < n; i++) {
        expect(ena_ring_cq_ready(&q, ENA_DESC_PHASE_BIT), "completion pending");
        ena_ring_cq_advance(&q);
    }
    expect(!ena_ring_cq_ready(&q, ENA_DESC_PHASE_BIT), "queue drained");
    expect(q.cq_phase == 1, "cq phase holds until the head wraps");
    expect(ena_ring_space(&q) == ENA_Q_DEPTH - 1, "space restored");

    /* The 8th submit wraps the tail and flips only the submission phase. */
    {
        uint16_t idx = (uint16_t)(q.tail & (q.depth - 1));
        uint8_t *slot = sq + idx * ENA_AQ_ENTRY_SIZE;
        ena_aq_get_feature(slot, q.next_id++, q.sq_phase, ENA_FEAT_DEVICE_ATTRIBUTES);
        ena_ring_doorbell(&q, slot, ENA_DESC_PHASE_BIT);
        expect(q.sq_phase == 0, "sq phase flipped on wrap");
        expect(q.cq_phase == 1, "cq phase unchanged by an sq wrap");
    }
}

static void test_io_cdesc(void) {
    uint8_t tx[ENA_TX_CDESC_SIZE];
    uint8_t rx[ENA_RX_CDESC_SIZE];
    ena_tx_cdesc_set(tx, 9, 1);
    expect(ena_tx_cdesc_phase(tx) == 1, "tx cdesc phase");
    expect(ena_tx_cdesc_req_id(tx) == 9, "tx cdesc id");
    ena_tx_cdesc_set(tx, 9, 0);
    expect(ena_tx_cdesc_phase(tx) == 0, "tx cdesc phase off");

    ena_rx_cdesc_set(rx, 4, 120, 1);
    expect(ena_rx_cdesc_phase(rx) == 1, "rx cdesc phase");
    expect(ena_rx_cdesc_length(rx) == 120, "rx cdesc length");
    expect(ena_rx_cdesc_req_id(rx) == 4, "rx cdesc id");
    uint32_t status = (uint32_t)rx[0] | ((uint32_t)rx[1] << 8) |
                      ((uint32_t)rx[2] << 16) | ((uint32_t)rx[3] << 24);
    expect((status >> 27) & 1, "rx cdesc last");
    expect((status >> 30) & 1, "rx cdesc buffer bit");
}

int main(void) {
    test_get_feature();
    test_create_queues();
    test_tx_rx_desc();
    test_ring_and_completion();
    test_io_cdesc();
    if (fails) {
        fprintf(stderr, "%d ena descriptor checks failed\n", fails);
        return 1;
    }
    printf("ena-desc: ok\n");
    return 0;
}
