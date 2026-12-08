#include "kernel.h"

void cios_export_callgraph(const char *syms[], size_t n)
{
	for (size_t i = 0; i < n; i++)
		cios_log_symbol(syms[i]);
}
