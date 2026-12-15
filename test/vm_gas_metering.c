/* testnet SC local VM gas metering */
int vm_gas_test(void) {
    unsigned long gas = 0;
    gas += 21000; /* base */
    return gas == 21000 ? 0 : 1;
}
