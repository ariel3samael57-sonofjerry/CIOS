"""Managed heap for the Skynet runtime.

Basic memory allocation and deallocation for Skynet (CIOS queue job
#562, M1): a fixed-capacity, first-fit free-list heap over a
``bytearray``, modelled on the freestanding kernel heap
(``kernel/heap.c``) so the runtime and the kernel share one
allocation story: 16-byte alignment, a 32-byte minimum block, split
on allocation, coalescing on free.

Addresses are integer offsets into the heap arena. ``alloc`` raises
:class:`OutOfMemory` instead of returning a null address, and
``free`` raises :class:`HeapError` on a double free or an unknown
address -- the heap never silently corrupts itself.

This module is the runtime's explicit heap. The tree-walking
evaluator still allocates values as plain Python objects; wiring the
evaluator's allocations through this heap (and the mark-and-sweep
collector in ``skynet/gc.py``, job #690) is the follow-up, not this
job. Nothing here touches the network, the filesystem, wallets, keys,
or live trading.
"""

from __future__ import annotations

__all__ = ["Heap", "HeapError", "OutOfMemory"]

ALIGN = 16
MIN_BLOCK = 32


class HeapError(ValueError):
    """Heap misuse: double free, unknown address, bad access, corruption."""


class OutOfMemory(HeapError):
    """An allocation could not be satisfied from the heap."""


class _Block:
    """One entry in the heap's block list (not stored in the arena)."""

    __slots__ = ("start", "size", "free")

    def __init__(self, start: int, size: int, free: bool) -> None:
        self.start = start
        self.size = size
        self.free = free


class Heap:
    """A fixed-capacity first-fit heap.

    ``capacity`` is the arena size in bytes. The arena starts as one
    free block; allocations carve payload out of free blocks and frees
    return it, coalescing with neighbouring free blocks.
    """

    def __init__(self, capacity: int) -> None:
        if capacity < MIN_BLOCK:
            raise ValueError(f"heap capacity must be at least {MIN_BLOCK}")
        self._capacity = capacity
        self._arena = bytearray(capacity)
        self._blocks = [_Block(0, capacity, True)]

    @property
    def capacity(self) -> int:
        return self._capacity

    @staticmethod
    def _align_up(size: int) -> int:
        return (size + ALIGN - 1) & ~(ALIGN - 1)

    def alloc(self, size: int) -> int:
        """Allocate at least ``size`` bytes; return the payload address.

        Sizes round up to 16-byte alignment with a 32-byte minimum,
        mirroring the kernel heap. Raises :class:`OutOfMemory` when
        no free block fits, :class:`ValueError` for ``size <= 0``.
        """
        if size <= 0:
            raise ValueError("alloc size must be positive")
        size = self._align_up(size)
        if size < MIN_BLOCK:
            size = MIN_BLOCK
        for block in self._blocks:
            if not block.free or block.size < size:
                continue
            if block.size >= size + MIN_BLOCK:
                # Split: the tail stays a free block.
                tail = _Block(block.start + size, block.size - size, True)
                block.size = size
                self._blocks.insert(self._blocks.index(block) + 1, tail)
            block.free = False
            return block.start
        raise OutOfMemory(f"heap of {self._capacity} bytes cannot serve {size}")

    def calloc(self, count: int, size: int) -> int:
        """Allocate ``count * size`` zeroed bytes; return the address."""
        if count <= 0 or size <= 0:
            raise ValueError("calloc count and size must be positive")
        total = count * size
        addr = self.alloc(total)
        self._arena[addr:addr + total] = b"\x00" * total
        return addr

    def realloc(self, addr: int, new_size: int) -> int:
        """Resize the allocation at ``addr``; return the (new) address.

        Grows in place when the following block is free and large
        enough; otherwise allocates elsewhere, copies, and frees the
        old block. Shrinking splits off the tail as a free block when
        it is at least ``MIN_BLOCK`` bytes.
        """
        if new_size <= 0:
            raise ValueError("realloc size must be positive")
        block = self._find(addr)
        new_size = self._align_up(new_size)
        if new_size < MIN_BLOCK:
            new_size = MIN_BLOCK
        if new_size <= block.size:
            self._shrink(block, new_size)
            return addr
        idx = self._blocks.index(block)
        nxt = self._blocks[idx + 1] if idx + 1 < len(self._blocks) else None
        if nxt is not None and nxt.free and block.size + nxt.size >= new_size:
            block.size += nxt.size
            del self._blocks[idx + 1]
            self._shrink(block, new_size)
            return addr
        new_addr = self.alloc(new_size)
        self._arena[new_addr:new_addr + block.size] = self._arena[
            addr:addr + block.size
        ]
        self.free(addr)
        return new_addr

    def free(self, addr: int) -> None:
        """Return the allocation at ``addr`` to the heap.

        Raises :class:`HeapError` on a double free or an address that
        is not the start of a live allocation. Neighbouring free
        blocks are coalesced into one.
        """
        block = self._find(addr)
        if block.free:
            raise HeapError(f"double free of address {addr}")
        block.free = True
        idx = self._blocks.index(block)
        nxt = self._blocks[idx + 1] if idx + 1 < len(self._blocks) else None
        if nxt is not None and nxt.free:
            block.size += nxt.size
            del self._blocks[idx + 1]
        if idx > 0:
            prev = self._blocks[idx - 1]
            if prev.free:
                prev.size += block.size
                del self._blocks[idx]

    def is_live(self, addr: int) -> bool:
        """True when ``addr`` starts a live (allocated) block.

        Used by the garbage collector (``skynet/gc.py``) so a sweep
        can tell a live object from one already freed behind its
        back. Unknown addresses are not live.
        """
        for block in self._blocks:
            if block.start == addr:
                return not block.free
        return False

    def read(self, addr: int, size: int) -> bytes:
        """Read ``size`` bytes from the live allocation at ``addr``."""
        block = self._containing(addr, size)
        return bytes(self._arena[addr:addr + size])

    def write(self, addr: int, data: bytes) -> None:
        """Write ``data`` into the live allocation at ``addr``."""
        self._containing(addr, len(data))
        self._arena[addr:addr + len(data)] = data

    def stats(self) -> dict:
        """Usage snapshot: capacity, used/free bytes, block counts."""
        used = sum(b.size for b in self._blocks if not b.free)
        free_blocks = [b for b in self._blocks if b.free]
        return {
            "capacity": self._capacity,
            "used": used,
            "free": self._capacity - used,
            "blocks": len(self._blocks),
            "free_blocks": len(free_blocks),
            "largest_free": max((b.size for b in free_blocks), default=0),
        }

    def check(self) -> bool:
        """Verify the block list is sorted, contiguous, and complete.

        Returns ``True`` when the heap is consistent; raises
        :class:`HeapError` on any corruption (overlap, gap, or a
        block outside the arena).
        """
        expect = 0
        for block in self._blocks:
            if block.start != expect:
                raise HeapError("heap block list is not contiguous")
            if block.size <= 0 or block.start + block.size > self._capacity:
                raise HeapError("heap block is out of range")
            expect = block.start + block.size
        if expect != self._capacity:
            raise HeapError("heap block list does not cover the arena")
        return True

    def _find(self, addr: int) -> _Block:
        for block in self._blocks:
            if block.start == addr:
                return block
        raise HeapError(f"free of unknown address {addr}")

    def _containing(self, addr: int, size: int) -> _Block:
        if size < 0 or addr < 0 or addr + size > self._capacity:
            raise HeapError("heap access out of range")
        for block in self._blocks:
            if block.start <= addr and addr + size <= block.start + block.size:
                if block.free:
                    raise HeapError("heap access to a free block")
                return block
        raise HeapError("heap access spans blocks")

    def _shrink(self, block: _Block, new_size: int) -> None:
        if block.size - new_size >= MIN_BLOCK:
            tail = _Block(block.start + new_size, block.size - new_size, True)
            block.size = new_size
            idx = self._blocks.index(block)
            self._blocks.insert(idx + 1, tail)
            nxt = self._blocks[idx + 2] if idx + 2 < len(self._blocks) else None
            if nxt is not None and nxt.free:
                tail.size += nxt.size
                del self._blocks[idx + 2]
