/* paper-only; freestanding C11 */
double pos_size(double vol, double regime) {
	if (vol <= 0.0) return 0.0;
	return regime / vol;
}
