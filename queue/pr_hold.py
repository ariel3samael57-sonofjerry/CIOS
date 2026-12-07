class PrHold:
    def __init__(self):
        self.shared_budget = {}

    def resume_batch(self, pr):
        if pr.id not in self.shared_budget:
            self.shared_budget[pr.id] = {'opens': [], 'last_opened_at': None}

        now = time.time()
        last_opened_at = self.shared_budget[pr.id]['last_opened_at']

        if last_opened_at is not None and now - last_opened_at < 120:
            raise Exception("Too many opens within 2 minutes")

        if len(self.shared_budget[pr.id]['opens']) >= 25:
            raise Exception("Too many opens in 30 minutes window")

        self.shared_budget[pr.id]['opens'].append(now)
        self.shared_budget[pr.id]['last_opened_at'] = now

def simulate_burst(pr_hold, num_opens):
    for _ in range(num_opens):
        try:
            pr = MockPr(id=_)
            pr_hold.resume_batch(pr)
        except Exception as e:
            print(f"Open {pr.id} failed: {e}")

class MockPr:
    def __init__(self, id):
        self.id = id
        self.opened_at = time.time()
