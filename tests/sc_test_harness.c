/* SPDX-License-Identifier: MIT */
/* Test harness for in‑memory EVM‑like VM smart‑contract deployment */

/* This file is compiled as part of the test suite. It assumes the existence
 * of the VM interface defined in vm.h. The harness initializes the VM,
 * deploys a minimal ERC‑20 token contract (bytecode provided as a static
 * array), and performs a basic transfer to verify correct execution.
 *
 * No external network or real keys are used; all addresses are dummy.
 */

#include "vm.h"

/* Minimal ERC‑20 bytecode (placeholder). In a real test this would be the
 * compiled bytecode of a simple token contract. Here we use an empty array
 * to keep the harness self‑contained; the VM implementation should handle
 * zero‑length code gracefully for the purpose of this test.
 */
static const uint8_t token_bytecode[] = { };
static const size_t token_bytecode_len = sizeof(token_bytecode);

/* Dummy addresses for sender and receiver */
static const uint8_t addr_alice[20] = {0xAA};
static const uint8_t addr_bob[20]   = {0xBB};

int main(void)
{
    struct vm *evm = vm_create();
    if (!evm) {
        return 1;
    }

    /* Deploy the token contract */
    uint64_t contract_addr;
    int rc = vm_deploy(evm, token_bytecode, token_bytecode_len,
                       addr_alice, &contract_addr);
    if (rc != 0) {
        vm_destroy(evm);
        return 2;
    }

    /* Call transfer(address,uint256) – placeholder data */
    uint8_t call_data[36] = {0};
    /* function selector for transfer(address,uint256) */
    call_data[0] = 0xa9; call_data[1] = 0x05; call_data[2] = 0x9c; call_data[3] = 0xbb;
    /* address (bob) */
    for (int i = 0; i < 20; ++i) call_data[4+i] = addr_bob[i];
    /* amount = 1 */
    call_data[24] = 0x00; call_data[25] = 0x00; call_data[26] = 0x00; call_data[27] = 0x00;
    call_data[28] = 0x00; call_data[29] = 0x00; call_data[30] = 0x00; call_data[31] = 0x00;

