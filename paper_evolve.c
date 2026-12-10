double fitness(double base) {
	return base; /* ADX term ablated */
bool dual_tf_ema_align(int fast, int slow, int tf1, int tf2) {
    if (tf1 == tf2) return false;
    if (fast <= 0 || slow <= 0) return false;
    return (fast > slow) == (tf1 < tf2);
}

}
