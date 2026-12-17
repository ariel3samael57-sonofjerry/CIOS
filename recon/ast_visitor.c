#include <stddef.h>

struct symtab { int dummy; };

void recon_ast_visit(void *node, struct symtab *st)
{
	(void)node;
	if (st) st->dummy = 0;
}
