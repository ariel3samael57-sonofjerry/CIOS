#include "evolve.h"

int evolve_search_spread_cap(struct evolve_ctx *ctx, int spread_bps) {
	if (spread_bps > ctx->max_spread) return 0;
	return evolve_search(ctx);
}

int evolve_search_session_filter(struct evolve_ctx *ctx, int hour) {
	if (hour < ctx->session_start || hour > ctx->session_end) return 0;
	return evolve_search(ctx);
}
