class Borg:
    def __init__(self, text):
        self.text = text
        self.stack = []

    def parse(self):
        while self.stack:
            current = self.stack.pop()
            if isinstance(current, str):
                self.stack.append(current)
            else:
                self.stack.append(current)
        return self.stack
