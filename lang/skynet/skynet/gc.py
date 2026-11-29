"""Mark-and-sweep garbage collector for Skynet heap memory.

Basic garbage collection for the Skynet runtime (CIOS queue job #690,
M1): a mark-and-sweep collector over the managed heap in
``skynet/memory.py``. The heap holds the bytes; the collector holds
the object graph -- every object the collector manages is a heap
allocation plus the set of heap addresses it references.

Collection is explicit (``collect()``): mark from the root set,
following references transitively, then sweep every unmarked object
back into the heap. Unreachable cycles are collected, because
mark-and-sweep never follows a reference out of an unreached object;
reachability, not reference counts, decides liveness.

Rules of the module:

- Only addresses the collector allocated are objects. References
  must point at objects the collector knows; ``alloc`` and
  ``set_refs`` raise :class:`skynet.memory.HeapError` otherwise.
- Heap addresses managed by the collector must not be freed
  directly through ``Heap.free``; the collector owns their lifetime.
  (The sweep tolerates a missing block and just drops the record.)
- Collection never runs on its own: the runtime calls ``collect()``
  when it wants to reclaim (at a safepoint, between statements, or
  when an allocation fails -- that wiring is a follow-up, not this
  job). Nothing here touches the network, the filesystem, wallets,
  keys, or live trading.
"""

from __future__ import annotations

from collections.abc import Iterable

from skynet.memory import Heap, HeapError

__all__ = ["GarbageCollector"]


class _GcObject:
    """One collector-managed object: a heap address and its refs."""

    __slots__ = ("addr", "refs", "marked")

    def __init__(self, addr: int, refs: set[int]) -> None:
        self.addr = addr
        self.refs = refs
        self.marked = False


class GarbageCollector:
    """Mark-and-sweep collector over a :class:`skynet.memory.Heap`.

    ``heap`` is shared: the runtime may also allocate manually from
    it, but only collector-allocated addresses are objects, and only
    those are ever swept.
    """

    def __init__(self, heap: Heap) -> None:
        self._heap = heap
        self._objects: dict[int, _GcObject] = {}
        self._roots: set[int] = set()
        self._collections = 0
        self._reclaimed = 0

    @property
    def heap(self) -> Heap:
        return self._heap

    def alloc(self, size: int, refs: Iterable[int] = ()) -> int:
        """Allocate an object of ``size`` bytes; return its address.

        ``refs`` are the heap addresses this object points at; each
        must already be an object the collector knows. Raises
        :class:`skynet.memory.HeapError` for an unknown reference and
        :class:`skynet.memory.OutOfMemory` when the heap is full.
        """
        ref_set = self._checked_refs(refs)
        addr = self._heap.alloc(size)
        self._objects[addr] = _GcObject(addr, ref_set)
        return addr

    def add_root(self, addr: int) -> None:
        """Pin ``addr`` as a collection root (it survives ``collect``)."""
        if addr not in self._objects:
            raise HeapError(f"cannot root unknown object {addr}")
        self._roots.add(addr)

    def remove_root(self, addr: int) -> None:
        """Unpin ``addr``; it becomes collectable when unreachable."""
        self._roots.discard(addr)

    def set_refs(self, addr: int, refs: Iterable[int]) -> None:
        """Replace the outgoing references of the object at ``addr``."""
        obj = self._objects.get(addr)
        if obj is None:
            raise HeapError(f"set_refs of unknown object {addr}")
        obj.refs = self._checked_refs(refs)

    def live_objects(self) -> list[int]:
        """Addresses of the objects currently tracked, in allocation order."""
        return list(self._objects)

    def collect(self) -> int:
        """Run one mark-and-sweep pass; return objects reclaimed.

        Marks from the roots, following references transitively, then
        frees every unmarked object back into the heap.
        """
        self._mark()
        reclaimed = self._sweep()
        self._collections += 1
        self._reclaimed += reclaimed
        return reclaimed

    def stats(self) -> dict:
        """Collector snapshot: objects, roots, collections, reclaimed."""
        return {
            "objects": len(self._objects),
            "roots": len(self._roots),
            "collections": self._collections,
            "reclaimed": self._reclaimed,
        }

    def _checked_refs(self, refs: Iterable[int]) -> set[int]:
        ref_set = set(refs)
        for ref in ref_set:
            if ref not in self._objects:
                raise HeapError(f"reference to unknown object {ref}")
        return ref_set

    def _mark(self) -> None:
        stack = list(self._roots)
        while stack:
            addr = stack.pop()
            obj = self._objects.get(addr)
            if obj is None or obj.marked:
                continue
            obj.marked = True
            stack.extend(obj.refs)

    def _sweep(self) -> int:
        reclaimed = 0
        for addr, obj in list(self._objects.items()):
            if obj.marked:
                obj.marked = False
                continue
            # The block may already be gone if the heap was touched
            # directly; drop the record either way.
            if self._heap.is_live(addr):
                self._heap.free(addr)
            del self._objects[addr]
            self._roots.discard(addr)
            reclaimed += 1
        return reclaimed
