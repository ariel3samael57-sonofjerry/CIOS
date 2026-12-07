class RingBuffer:
    def __init__(self, capacity):
        if capacity < 1:
            raise ValueError("Capacity must be greater than 0")
        self.capacity = capacity
        self.buffer = [None] * capacity
        self.head = 0
        self.tail = 0
        self.size = 0

    def push(self, x):
        if self.is_full():
            self.head = (self.head + 1) % self.capacity
        else:
            self.size += 1
        self.buffer[self.tail] = x
        self.tail = (self.tail + 1) % self.capacity

    def to_list(self):
        result = []
        for i in range(self.size):
            idx = (self.head + i) % self.capacity
            result.append(self.buffer[idx])
        return result

    def __len__(self):
        return self.size

    def is_full(self):
        return self.size == self.capacity

if __name__ == "__main__":
    rb = RingBuffer(3)
    rb.push(1)
    rb.push(2)
    rb.push(3)
    rb.push(4)
    assert rb.to_list() == [2, 3, 4], "Test 1 failed"
    assert len(rb) == 3, "Test 2 failed"
    assert rb.is_full(), "Test 3 failed"

    rb = RingBuffer(2)
    assert rb.to_list() == [], "Test 4 failed"
    assert len(rb) == 0, "Test 5 failed"
    assert not rb.is_full(), "Test 6 failed"

    rb = RingBuffer(0)
    try:
        rb.push(1)
    except ValueError:
        pass
    else:
        assert False, "Test 7 failed"

    print("PASS")
