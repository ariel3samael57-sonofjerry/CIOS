/* simple RC low-pass simulator, freestanding C11 */
static double rc_state = 0.0;

double rc_step(double in, double alpha) {
    rc_state += alpha * (in - rc_state);
    return rc_state;
}

void rc_reset(void) {
    rc_state = 0.0;
}
