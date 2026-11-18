# Display

<!-- drafted by the CIOS dev queue (job #226, model tier mid); needs human review -->
## Display server protocol

CIOS does not expose the framebuffer to arbitrary code. The compositor owns the framebuffer, and every other component draws through it rather than writing scanout memory directly. The display state lives in `kernel/display.c` (58 lines), which keeps a single static flag, `owner_mode`, recording which mode currently owns the display. Mode changes are therefore serialized through that one variable rather than through per-client state.

The drawing surface itself comes from `kernel/fb.c` (313 lines), which sets up the framebuffer together with the boot page tables from `entry.asm`. Glyph rendering is provided by `kernel/fb_hal.c` (64 lines), a minimal 8x8 font covering ASCII 32 through 127, with first glyph rows present only for digits and letters. Text output on the legacy path goes through `kernel/console.c` (67 lines), which writes to VGA memory at `0xB8000`.

The desktop layer is `kernel/gui.c` (1084 lines), described in the tree as the CIOS Desktop, Phase F (G0/G1). It is the component that presents windows and consumes the framebuffer owned by the compositor.

There is no separate wire-format file for the protocol in the source tree; the contract is the in-kernel framebuffer plus the `owner_mode` flag in `kernel/display.c`. Clients that need to change what is displayed go through the compositor, and the compositor is the only writer of scanout memory.
