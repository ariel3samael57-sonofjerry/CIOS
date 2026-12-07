class TraceJournal:
    def __init__(self):
        self.allocations = []
        self.next_addr = 0x1000

    def malloc(self, size, tag):
        aligned_size = ((size + 15) & ~15)
        addr = self.next_addr
        self.allocations.append((addr, aligned_size, tag))
        self.next_addr += aligned_size
        return addr

    def free(self, addr):
        for i, (a, s, t) in enumerate(self.allocations):
            if a == addr:
                del self.allocations[i]
                return
        raise ValueError("Freeing unknown address")

    def leaks(self):
        return self.allocations[:]

    def double_free(self, addr):
        try:
            self.free(addr)
        except ValueError:
            pass
        else:
            raise ValueError("Double-free detected")

if __name__ == "__main__":
    journal = TraceJournal()
    a = journal.malloc(16, "buf")
    b = journal.malloc(32, "node")
    journal.free(a)
    assert journal.leaks() == [(b, 32, "node")]
    try:
        journal.free(a)
    except ValueError as e:
        print(e)  # Should print "Freeing unknown address"
    else:
        assert False, "Expected ValueError"
