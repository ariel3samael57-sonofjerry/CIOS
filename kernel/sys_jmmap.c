/* journaled memory map syscall stub */
long sys_jmmap(unsigned long addr, unsigned long len, unsigned long prot,
               unsigned long flags, unsigned long fd, unsigned long off)
{
    (void)addr; (void)len; (void)prot; (void)flags; (void)fd; (void)off;
    return 0;
}
