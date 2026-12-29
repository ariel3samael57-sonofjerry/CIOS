static const struct {
    uint64_t jobId;
    uint32_t periodIndex;
    uint64_t total;
    uint16_t fp16_tflops;
} erc8579_vectors[] = {
    {1, 0, 100, 0x3C00}, /* per-period match */
    {1, 1, 200, 0x4000}, /* mismatched index */
    {2, 0, 150, 0x3800}, /* permuted totals */
    {3, 0, 120, 0x3A00}, /* independent totals */
    {4, 0, 180, 0x3E00}, /* beacon offset */
    {5, 0, 90,  0x3400}, /* A100/A40 floor */
};
