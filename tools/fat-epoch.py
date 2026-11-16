#!/usr/bin/env python3
"""Stamp every FAT32 directory timestamp with a fixed UTC epoch.

mtools writes "now" into directory entries. The boot sector is left alone.
Long-name entries are not timestamps; their bytes are name data.
"""
from __future__ import annotations

import datetime
import sys


def main() -> int:
    if len(sys.argv) != 3:
        print("usage: fat-epoch.py <fat-image> <unix-epoch>", file=sys.stderr)
        return 2
    path, epoch_s = sys.argv[1], int(sys.argv[2])
    with open(path, "rb") as fh:
        data = bytearray(fh.read())
    if data[510:512] != b"\x55\xaa":
        print("fat-epoch: missing boot signature", file=sys.stderr)
        return 1
    if data[82:87] != b"FAT32":
        print("fat-epoch: not a FAT32 volume", file=sys.stderr)
        return 1

    bps = int.from_bytes(data[11:13], "little")
    spc = data[13]
    reserved = int.from_bytes(data[14:16], "little")
    nfats = data[16]
    spf = int.from_bytes(data[36:40], "little")
    root = int.from_bytes(data[44:48], "little")
    if bps == 0 or spc == 0 or nfats == 0 or spf == 0 or root < 2:
        print("fat-epoch: corrupt BPB", file=sys.stderr)
        return 1
    total = int.from_bytes(data[32:36], "little")
    first = reserved + nfats * spf
    clusters = (total - first) // spc if total > first else 0
    # EDK2 FatOpenDevice rejects FAT32 below this (it expects FAT16 instead).
    if clusters < 65525:
        print(
            f"fat-epoch: FAT32 has {clusters} clusters; OVMF needs at least 65525",
            file=sys.stderr,
        )
        return 1

    fat_off = reserved * bps
    data_off = (reserved + nfats * spf) * bps
    cluster_bytes = spc * bps

    when = datetime.datetime.fromtimestamp(epoch_s, datetime.timezone.utc)
    dos_date = ((when.year - 1980) << 9) | (when.month << 5) | when.day
    dos_time = (when.hour << 11) | (when.minute << 5) | (when.second // 2)
    date_b = dos_date.to_bytes(2, "little")
    time_b = dos_time.to_bytes(2, "little")

    def fat_next(cluster: int) -> int:
        off = fat_off + cluster * 4
        return int.from_bytes(data[off:off + 4], "little") & 0x0FFFFFFF

    def cluster_off(cluster: int) -> int:
        return data_off + (cluster - 2) * cluster_bytes

    def fix(ent: int) -> None:
        data[ent + 13] = 0
        data[ent + 14:ent + 16] = time_b
        data[ent + 16:ent + 18] = date_b
        data[ent + 18:ent + 20] = date_b
        data[ent + 22:ent + 24] = time_b
        data[ent + 24:ent + 26] = date_b

    seen: set[int] = set()

    def walk(start: int) -> None:
        cluster = start
        subs: list[int] = []
        while 2 <= cluster < 0x0FFFFFF8:
            if cluster in seen:
                break
            seen.add(cluster)
            base = cluster_off(cluster)
            end = False
            for i in range(0, cluster_bytes, 32):
                ent = base + i
                name0 = data[ent]
                if name0 == 0x00:
                    end = True
                    break
                attr = data[ent + 11]
                if name0 == 0xE5 or attr == 0x0F:
                    continue
                fix(ent)
                raw = bytes(data[ent:ent + 11])
                if attr & 0x10 and raw not in (b".          ", b"..         "):
                    hi = int.from_bytes(data[ent + 20:ent + 22], "little")
                    lo = int.from_bytes(data[ent + 26:ent + 28], "little")
                    child = (hi << 16) | lo
                    if child >= 2:
                        subs.append(child)
            if end:
                break
            cluster = fat_next(cluster)
        for child in subs:
            walk(child)

    walk(root)
    with open(path, "wb") as fh:
        fh.write(data)
    return 0


if __name__ == "__main__":
    sys.exit(main())
