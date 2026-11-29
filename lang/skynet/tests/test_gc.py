"""Tests for the Skynet mark-and-sweep collector (skynet/gc.py, job #690)."""

from __future__ import annotations

import pytest

from skynet.gc import GarbageCollector
from skynet.memory import Heap, HeapError, OutOfMemory


def test_root_keeps_object_alive():
    gc = GarbageCollector(Heap(1024))
    p = gc.alloc(64)
    gc.add_root(p)
    assert gc.collect() == 0
    assert gc.live_objects() == [p]
    gc.remove_root(p)
    assert gc.collect() == 1
    assert gc.live_objects() == []


def test_unrooted_object_is_collected():
    gc = GarbageCollector(Heap(1024))
    p = gc.alloc(64)
    gc.heap.write(p, b"data")
    assert gc.collect() == 1
    assert gc.heap.stats()["used"] == 0


def test_transitive_reachability():
    gc = GarbageCollector(Heap(1024))
    child = gc.alloc(64)
    parent = gc.alloc(64, refs=[child])
    gc.add_root(parent)
    assert gc.collect() == 0
    assert set(gc.live_objects()) == {parent, child}
    # Dropping the parent's reference makes the child unreachable.
    gc.set_refs(parent, [])
    assert gc.collect() == 1
    assert gc.live_objects() == [parent]


def test_unreachable_cycle_is_collected():
    gc = GarbageCollector(Heap(1024))
    a = gc.alloc(64)
    b = gc.alloc(64, refs=[a])
    gc.set_refs(a, [b])  # a <-> b, no root
    assert gc.collect() == 2
    assert gc.live_objects() == []


def test_rooted_cycle_survives():
    gc = GarbageCollector(Heap(1024))
    a = gc.alloc(64)
    b = gc.alloc(64, refs=[a])
    gc.set_refs(a, [b])
    gc.add_root(a)
    assert gc.collect() == 0
    assert set(gc.live_objects()) == {a, b}
    gc.remove_root(a)
    assert gc.collect() == 2


def test_self_reference():
    gc = GarbageCollector(Heap(1024))
    a = gc.alloc(64)
    gc.set_refs(a, [a])
    assert gc.collect() == 1  # unrooted self-cycle is garbage
    b = gc.alloc(64)
    gc.set_refs(b, [b])
    gc.add_root(b)
    assert gc.collect() == 0
    gc.remove_root(b)
    assert gc.collect() == 1


def test_live_data_survives_collection():
    gc = GarbageCollector(Heap(1024))
    p = gc.alloc(64)
    gc.heap.write(p, b"keep me")
    gc.add_root(p)
    gc.alloc(64)  # garbage, collected below
    assert gc.collect() == 1
    assert gc.heap.read(p, 7) == b"keep me"


def test_reclaimed_space_is_reusable():
    gc = GarbageCollector(Heap(256))
    p = gc.alloc(64)
    assert gc.collect() == 1
    q = gc.alloc(64)
    assert q == p  # the swept block is handed out again
    gc.add_root(q)
    assert gc.collect() == 0
    gc.remove_root(q)
    assert gc.collect() == 1


def test_unknown_refs_and_roots_rejected():
    gc = GarbageCollector(Heap(1024))
    p = gc.alloc(64)
    with pytest.raises(HeapError):
        gc.alloc(64, refs=[999])
    with pytest.raises(HeapError):
        gc.set_refs(p, [999])
    with pytest.raises(HeapError):
        gc.set_refs(999, [])
    with pytest.raises(HeapError):
        gc.add_root(999)
    gc.remove_root(999)  # removing a non-root is a no-op


def test_out_of_memory_propagates():
    gc = GarbageCollector(Heap(128))
    gc.alloc(64)
    gc.alloc(64)
    with pytest.raises(OutOfMemory):
        gc.alloc(64)


def test_stats_accounting():
    gc = GarbageCollector(Heap(1024))
    a = gc.alloc(64)
    b = gc.alloc(64)
    gc.add_root(a)
    assert gc.stats() == {
        "objects": 2,
        "roots": 1,
        "collections": 0,
        "reclaimed": 0,
    }
    assert gc.collect() == 1  # b reclaimed, a rooted
    assert gc.stats() == {
        "objects": 1,
        "roots": 1,
        "collections": 1,
        "reclaimed": 1,
    }
    gc.remove_root(a)
    assert gc.collect() == 1
    assert gc.stats()["reclaimed"] == 2


def test_mixed_sequence():
    gc = GarbageCollector(Heap(4096))
    roots = [gc.alloc(64) for _ in range(3)]
    for r in roots:
        gc.add_root(r)
    garbage = [gc.alloc(32) for _ in range(10)]
    # Link the roots in a chain; the garbage stays unreferenced.
    gc.set_refs(roots[0], [roots[1]])
    gc.set_refs(roots[1], [roots[2]])
    assert gc.collect() == 10
    assert set(gc.live_objects()) == set(roots)
    assert gc.heap.check()
    for r in roots:
        gc.remove_root(r)
    assert gc.collect() == 3
    assert gc.heap.stats()["used"] == 0
