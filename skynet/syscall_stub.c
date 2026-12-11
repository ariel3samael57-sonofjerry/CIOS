/* kernel syscall stub (extracted) */
static long
sys_stub(long nr, long a, long b, long c)
{
	(void)nr; (void)a; (void)b; (void)c;
	return 0;
}
