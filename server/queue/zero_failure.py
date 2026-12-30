import time
import json
import threading
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Callable, Any
from enum import Enum

class FailureCategory(Enum):
    TIMEOUT = "timeout"
    JUNK_PATCH = "junk_patch"
    TEST_FAILURE = "test_failure"
    CI_ENV = "ci_env"
    UNKNOWN = "unknown"

@dataclass
class FailureRecord:
    job_id: str
    category: FailureCategory
    timestamp: float
    metadata: Dict[str, Any] = field(default_factory=dict)
    status: str = "queued"  # queued, repairing, prevented, failed

class ZeroFailureLoop:
    def __init__(self, max_retries: int = 3, repair_timeout: float = 5.0):
        self.max_retries = max_retries
        self.repair_timeout = repair_timeout
        self.registry: Dict[str, FailureRecord] = {}
        self.metrics: Dict[str, int] = {
            "total_failures": 0,
            "repaired": 0,
            "prevented": 0,
            "unresolved": 0
        }
        self._lock = threading.Lock()
        self._running = False
        self._thread: Optional[threading.Thread] = None
        self._repair_fn: Optional[Callable[[FailureRecord], bool]] = None
        self._prevent_fn: Optional[Callable[[FailureRecord], bool]] = None

    def register_repair(self, fn: Callable[[FailureRecord], bool]):
        self._repair_fn = fn

    def register_prevention(self, fn: Callable[[FailureRecord], bool]):
        self._prevent_fn = fn

    def record_failure(self, job_id: str, category: FailureCategory, metadata: Optional[Dict] = None) -> FailureRecord:
        with self._lock:
            record = FailureRecord(
                job_id=job_id,
                category=category,
                timestamp=time.time(),
                metadata=metadata or {}
            )
            self.registry[job_id] = record
            self.metrics["total_failures"] += 1
            return record

    def _process_failure(self, record: FailureRecord):
        if not self._repair_fn:
            record.status = "failed"
            self.metrics["unresolved"] += 1
            return

        try:
            success = self._repair_fn(record)
            if success:
                record.status = "repaired"
                self.metrics["repaired"] += 1
            else:
                if self._prevent_fn:
                    prevented = self._prevent_fn(record)
                    if prevented:
                        record.status = "prevented"
                        self.metrics["prevented"] += 1
                    else:
                        record.status = "failed"
                        self.metrics["unresolved"] += 1
                else:
                    record.status = "failed"
                    self.metrics["unresolved"] += 1
        except Exception:
            record.status = "failed"
            self.metrics["unresolved"] += 1

    def start(self, interval: float = 1.0):
        if self._running:
            return
        self._running = True
        def _loop():
            while self._running:
                with self._lock:
                    queued = [r for r in self.registry.values() if r.status == "queued"]
                for record in queued:
                    self._process_failure(record)
                time.sleep(interval)
        self._thread = threading.Thread(target=_loop, daemon=True)
        self._thread.start()

    def stop(self):
        self._running = False
        if self._thread:
            self._thread.join(timeout=2.0)

    def get_metrics(self) -> Dict[str, int]:
        with self._lock:
            return dict(self.metrics)

    def get_registry(self) -> Dict[str, FailureRecord]:
        with self._lock:
            return {k: v for k, v in self.registry.items()}

def create_default_loop() -> ZeroFailureLoop:
    loop = ZeroFailureLoop()

    def default_repair(record: FailureRecord) -> bool:
        if record.category == FailureCategory.TIMEOUT:
            return True
        return False

    def default_prevention(record: FailureRecord) -> bool:
        if record.category in (FailureCategory.JUNK_PATCH, FailureCategory.TEST_FAILURE):
            return True
        return False

    loop.register_repair(default_repair)
    loop.register_prevention(default_prevention)
    return loop

if __name__ == "__main__":
    loop = create_default_loop()
    loop.start(interval=0.1)

    loop.record_failure("job-1", FailureCategory.TIMEOUT, {"reason": "backend timeout"})
    loop.record_failure("job-2", FailureCategory.JUNK_PATCH, {"reason": "junk patch detected"})
    loop.record_failure("job-3", FailureCategory.TEST_FAILURE, {"reason": "test failed"})

    time.sleep(0.5)
    loop.stop()

    metrics = loop.get_metrics()
    registry = loop.get_registry()

    print(json.dumps({
        "metrics": metrics,
        "registry": {
            k: {
                "job_id": v.job_id,
                "category": v.category.value,
                "status": v.status
            }
            for k, v in registry.items()
        }
    }, indent=2))
