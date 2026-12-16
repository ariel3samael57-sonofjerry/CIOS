void cios_sim_step(void) {
    /* basic circuit step */
int step_circuit(float *state, int n) {
    linalg_matvec(state, n);
    return hdl_step(state, n);
}

}

int cios_sim_init(void) {
    return 0;
}
