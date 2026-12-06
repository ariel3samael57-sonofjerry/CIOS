# DRIVERS D10: GOP framebuffer hardening (design)

<!-- queue job #2257 (doc section: design) for parent goal "DRIVERS D10: GOP framebuffer hardening - >4GiB WC mapping, format-generic present, damage double-buffer, Limine native mode selection". Written by Grok direct from the source on main: kernel/fb.c, kernel/fb_hal.c, kernel/damage.c, boot/limine.conf. -->

## 1. Current state (verified in source)

| Area | Today (file:function) | Consequence |
|---|---|---|
| Discovery | `fb.c:fb_init` walks the multiboot2 tags (type 8) and accepts the framebuffer only if `bpp == 32 && addr != 0` | 15, 16 and 24 bpp modes leave the console without graphics |
| Pixel format | `mb2_tag_fb` parses `rpos/rmask/gpos/gmask/bpos/bmask`, but the values are never stored or used | Colours are written as 0x00RRGGBB, so a BGR or other mask order gets the wrong colours |
| Mapping | `fb.c:map_fb_range` adds 2 MiB identity pages through `pdpt_boot[0..3]` and **skips anything with `pdpti > 3`** (above 4 GiB) | A framebuffer above 4 GiB is left unmapped while `fb.active` stays 1, so the first draw page-faults |
| Caching | The PDEs set only `P|W|PS`, with no PAT/PCD/PWT bits | The framebuffer is mapped with the default cache type. There is no write-combining, so blits are slow on real GOP hardware |
| TLB | It reloads CR3 after mapping | Correct but heavy. Fine at boot |
| Size | `fb_map` uses `max(pitch*height, width*height*4)` and adds 2 MiB of padding | OK. The padding can touch the next 2 MiB of physical space |
| Drawing | `fb_clear`, `fb_fill_rect`, `fb_pixel` and `fb_get_pixel` write straight to the front buffer | Tearing; no damage-driven present |
| **Bug** | `fb_put_pixel`: `(uint32_t *)(fb.addr + y*fb.pitch + x*4)` with `fb.addr` typed `uint32_t *` | The pointer arithmetic is scaled by 4, so the offset is **4× too large**. Any `y > 0` writes past the framebuffer. The sibling functions `fb_pixel` and `fb_fill_rect` cast to `uint8_t *` first and are correct. |
| HAL | `fb_hal.c` has its own `gfb` copy and an 8×8 "block" font stub (`font8` is unused). `fb_hal_set` forces `bpp = 32` | There are two framebuffer state structs to keep in sync |
| Damage | `damage.c` keeps a ring of `DMG_MAX = 32` rects with per-client posting and `damage_poll` | The ring exists but nothing presents from it yet |
| Screenshot | `fb_screenshot` returns `-1` | Not implemented |
| Boot | `boot/limine.conf` boots with `protocol: multiboot2` and `kernel_cmdline: cios.gui=0` | Limine's native protocol (framebuffer list and mode selection) isn't used |

## 2. Design

### 2.1 Fix first (P0, one line)

`fb_put_pixel` should compute `(uint32_t *)((uint8_t *)fb.addr + y*fb.pitch) + x`, matching `fb_pixel`. A host test (part 4) catches a regression.

### 2.2 Format-generic present

- Store the format in `fb_info`: `bpp`, plus `{r,g,b}{pos,size}` from the tag (multiboot2 gives `*mask` as a size in bits).
- Accept 32, 24 and 16 bpp. Reject anything else, and log the reason with `console_write` instead of failing silently.
- Draw internally only in a fixed 32-bit XRGB8888 **back buffer** (2.4). A single `fb_present_rect(x,y,w,h)` converts back-buffer pixels to the device format:
  - 32 bpp with the native mask: plain copy of the row span.
  - 32 bpp with a different order: per-pixel shift and mask.
  - 24 bpp: 3-byte stores.
  - 16 bpp: RGB565 or RGB555 by mask, truncating.
- `fb_get_pixel` and the planned `fb_screenshot` read the back buffer, never VRAM. That makes them faster and independent of the device format.

### 2.3 Mapping above 4 GiB with write-combining

- Map the framebuffer into a dedicated kernel virtual window (for example, PML4 slot 510 at `0xFFFFFF0000000000`) using 2 MiB pages. This replaces the identity map, so physical addresses above 4 GiB work. Stop extending the identity map through `pdpt_boot`.
- Allocate the PDPT and PD pages from `pmm` instead of the four fixed `pd_fb*` arrays, which limit coverage to 4 GiB.
- WC: program `IA32_PAT` (MSR 0x277) once at boot so that PAT entry 1 = WC (0x01), keeping the other entries at their power-on defaults. Then select entry 1 in the framebuffer PDEs with **PWT=1, PCD=0, PAT=0**. The PAT index is PAT·4 + PCD·2 + PWT, so the PAT bit (bit 12 in a 2 MiB PDE) stays clear. (Correction: an earlier revision said to set the PAT bit, which would select entry 5, not entry 1. #2501 implements PWT-only.) Check `CPUID.01H:EDX.PAT[16]` first and fall back to UC- without WC.
- Map `round_up(pitch*height, 2 MiB)` instead of adding a fixed 2 MiB, so the map doesn't reach into the neighbouring physical range.
- If mapping fails, set `fb.active = 0` and keep the serial console. Never leave a framebuffer active but unmapped.

### 2.4 Damage-driven double buffer

- Allocate the back buffer at `width*height*4` from `pmm`, sized once at mode set.
- All `fb_*` draw calls write to the back buffer and post `damage_post(x,y,w,h)`.
- `fb_flush()` drains `damage_poll()`, merges overlapping rects (or falls back to the full screen when the ring is near `DMG_MAX`), and calls `fb_present_rect` for each rect. The flush is called from the GUI frame tick or after console output.
- Present writes go through WC memory, so the stores are sequential row spans. One `sfence` at the end of the flush.
- `fb_hal.c` becomes a thin wrapper over the same `fb_info` (remove the duplicate `gfb`), keeping its weak `arch_fb_*` hooks for aarch64 `fb_ramfb.c`.

### 2.5 Limine native mode selection

- Add a second Limine entry with `protocol: limine`, keeping the multiboot2 entry as the fallback. The kernel requests the framebuffer through the Limine framebuffer request, which supplies the full mode list and mask info.
- Choose the mode by preference: a `cios.fb=WxH` cmdline override, then the largest mode ≤ 1920×1080 at 32 bpp, then any 32 bpp mode, then the largest 24 or 16 bpp mode.
- `cios.gui=0` keeps meaning "no GUI". The framebuffer console can still come up.

## 3. Order of work

1. P0: the `fb_put_pixel` fix plus a test.
2. Store the format and add the bpp acceptance path. No behaviour change yet for 32 bpp XRGB.
3. Back buffer, damage flush and `fb_present_rect`.
4. The high virtual window with pmm-allocated tables.
5. PAT/WC.
6. The Limine native protocol entry.

Each step boots under QEMU std-VGA (`x86_smoke`) before the next. AIOS CI must stay green.

## 4. Tests

- **Host.** Build `fb.c`'s draw paths against a fake `fb_info` that points to a heap buffer with a pitch larger than `width*4`. Assert that `fb_put_pixel(x, y)` lands at `y*pitch + 4x` and that nothing is written outside `[0, pitch*height)`. This fails on main today because of the bug in part 1.
- **Host.** `fb_present_rect` round-trips for the 32 RGB, 32 BGR, 24 and 565 formats.
- **Host.** Damage merge: overlapping rects, and the full-screen fallback when the ring is full.
- **QEMU.** `-device VGA` and `-device bochs-display` at 1024×768×32. A framebuffer placed above 4 GiB with `-m 6G` and a 64-bit BAR. A checksum of the back buffer after a scripted draw is compared with VRAM.

## 5. Risks

- Programming PAT changes the meaning of existing PCD/PWT combinations. Keep entries 0, 2, 3 and 4–7 at their defaults and change only entry 1.
- A 1080p back buffer is about 8 MiB. Size it from pmm and degrade to direct drawing if the allocation fails.
