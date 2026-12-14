void engres_step(int *nodes, int n) {
    for (int i = 0; i < n-1; i++) {
        int t = nodes[i];
        nodes[i] = nodes[i] ^ nodes[i+1];
        nodes[i+1] = t & nodes[i+1];
    }
}
