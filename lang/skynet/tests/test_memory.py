"""Tests for the Skynet managed heap (skynet/memory.py, job #562)."""

from __future__ import annotations

import pytest

from skynet.memory import Heap, HeapError, OutOfMemory


def test_alloc_free_and_reuse():
    heap = Heap(1024)
    p1 = heap.alloc(64)
    heap.write(p1, b"A" * 64)
    assert heap.read(p1, 64) == b"A" * 64
    heap.free(p1)
    p2 = heap.alloc(64)
    assert p2 == p1  # freed block is reused
    heap.free(p2)


def test_allocations_are_distinct():
    heap = Heap(1024)
    ptrs = [heap.alloc(128) for _ in range(5)]
    assert len(set(ptrs)) == 5
    for p in ptrs:
        heap.free(p)


def test_alignment_and_minimum_block():
    heap = Heap(256)
    p = heap.alloc(1)  # rounds up to the 32-byte minimum
    assert p == 0
    assert heap.stats()["used"] == 32
    heap.free(p)


def test_split_and_coalesce():
    heap = Heap(1024)
    big = heap.alloc(512)
    assert heap.stats()["largest_free"] == 1024 - 512
    heap.free(big)
    # The freed block coalesces with the tail: one free block again.
    assert heap.stats() == {
        "capacity": 1024,
        "used": 0,
        "free": 1024,
        "blocks": 1,
        "free_blocks": 1,
        "largest_free": 1024,
    }
    a = heap.alloc(128)
    b = heap.alloc(128)
    c = heap.alloc(128)
    heap.free(b)  # middle block freed; neighbours still live
    assert heap.stats()["largest_free"] == 1024 - 3 * 128
    heap.free(a)
    heap.free(c)  # everything free again: fully coalesced
    assert heap.stats()["free_blocks"] == 1
    assert heap.stats()["largest_free"] == 1024


def test_out_of_memory():
    heap = Heap(256)
    with pytest.raises(OutOfMemory):
        heap.alloc(257)
    with pytest.raises(ValueError):
        heap.alloc(0)
    with pytest.raises(ValueError):
        Heap(16)


def test_double_free_and_unknown_address():
    heap = Heap(256)
    p = heap.alloc(64)
    heap.free(p)
    with pytest.raises(HeapError):
        heap.free(p)  # double free
    with pytest.raises(HeapError):
        heap.free(999)
    with pytest.raises(HeapError):
        heap.free(p + 1)  # not a block start


def test_free_block_access_rejected():
    heap = Heap(256)
    p = heap.alloc(64)
    heap.free(p)
    with pytest.raises(HeapError):
        heap.read(p, 8)
    with pytest.raises(HeapError):
        heap.write(p, b"x")


def test_bounds_checked():
    heap = Heap(256)
    p = heap.alloc(64)
    with pytest.raises(HeapError):
        heap.read(p, 65)  # past the end of the allocation
    with pytest.raises(HeapError):
        heap.write(p, b"x" * 65)
    with pytest.raises(HeapError):
        heap.read(p + 64, 1)  # starts in the next block
    heap.free(p)


def test_calloc_zeroes():
    heap = Heap(256)
    p = heap.alloc(64)
    heap.write(p, b"Z" * 64)
    heap.free(p)
    q = heap.calloc(4, 16)
    assert q == p  # same block, reused
    assert heap.read(q, 64) == b"\x00" * 64
    heap.free(q)


def test_realloc_preserves_and_grows():
    heap = Heap(1024)
    p = heap.alloc(64)
    heap.write(p, b"hello")
    q = heap.realloc(p, 128)
    assert heap.read(q, 5) == b"hello"
    assert heap.stats()["used"] == 128
    r = heap.realloc(q, 32)  # shrink
    assert heap.read(r, 5) == b"hello"
    assert heap.stats()["used"] == 32
    heap.free(r)


def test_realloc_grows_in_place_when_possible():
    heap = Heap(1024)
    p = heap.alloc(64)
    heap.write(p, b"data")
    # The block after p is free, so growing absorbs it in place.
    q = heap.realloc(p, 256)
    assert q == p
    assert heap.read(q, 4) == b"data"
    heap.free(q)


def test_stats_accounting():
    heap = Heap(512)
    assert heap.stats() == {
        "capacity": 512,
        "used": 0,
        "free": 512,
        "blocks": 1,
        "free_blocks": 1,
        "largest_free": 512,
    }
    a = heap.alloc(64)
    b = heap.alloc(64)
    stats = heap.stats()
    assert stats["used"] == 128
    assert stats["free"] == 384
    heap.free(a)
    heap.free(b)
    assert heap.stats()["used"] == 0


def test_is_live():
    heap = Heap(256)
    p = heap.alloc(64)
    assert heap.is_live(p)
    assert not heap.is_live(p + 1)
    assert not heap.is_live(999)
    heap.free(p)
    assert not heap.is_live(p)


def test_check_after_mixed_sequence():
    heap = Heap(4096)
    live = []
    for i in range(20):
        live.append(heap.alloc(16 + 16 * (i % 5)))
    for i, p in enumerate(live):
        if i % 3 == 0:
            heap.free(p)
    assert heap.check()
    for i, p in enumerate(live):
        if i % 3 != 0:
            heap.free(p)
    assert heap.check()
    assert heap.stats()["free_blocks"] == 1
