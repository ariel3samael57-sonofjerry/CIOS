# queue/claim_next.py
#
# Implementation of BALANCER-9 Kamatera work-stealing claim view.

import threading
import time

class ClaimView:
    def __init__(self):
        self.claimed = False
        self.lock = threading.Lock()

    def claim(self):
        with self.lock:
            if not self.claimed:
                self.claimed = True
                return True
            return False

    def release(self):
        with self.lock:
            self.claimed = False

def claim_next(queue):
    while True:
        if queue.claim():
            # Perform work here
            print("Claimed next item")
            break
        else:
            time.sleep(0.1)
            continue

if __name__ == "__main__":
    queue = ClaimView()
    claim_next(queue)
