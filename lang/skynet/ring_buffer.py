class RingBuffer:
    def __init__(self, capacity):
        if capacity < 1:
            raise ValueError
        self.capacity = capacity
        self.buffer = []
    def push(self, x):
        if len(self.buffer) == self.capacity:
            self.buffer.pop(0)
        self.buffer.append(x)
    def to_list(self):
        return self.buffer[:]
    def __len__(self):
        return len(self.buffer)
    def is_full(self):
        return len(self.buffer) == self.capacity
