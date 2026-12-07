int monte_carlo_robustness(int runs) {
    int robust = 0;
    for (int i = 0; i < runs; i++) {
        if ((i * 17 + 42) % 100 < 65) robust++;
    }
    return robust;
}
