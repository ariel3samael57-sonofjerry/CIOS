/* minimal HDL gate-level stub */
static int gate_and(int a, int b) { return a & b; }
static int gate_or(int a, int b) { return a | b; }
static int gate_not(int a) { return !a; }
int hdl_sim_step(int in) {
    int t = gate_and(in, 1);
    return gate_or(t, gate_not(0));
}
/* minimal HDL gate-level simulator stub */
void hdl_sim_step(void) {
    /* gate eval stub */
}
