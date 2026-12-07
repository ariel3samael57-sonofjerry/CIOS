#include "skynet.h"

const char *skynet_lsp_hover_num(uint64_t v) {
	if (v == 0) return "zero literal";
	return "numeric literal";
}
