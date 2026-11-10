# Accessibility — Conscious Intelligence Operating System (CIOS), Phase Z

This note shipped with the Conscious Intelligence Operating System (CIOS) source.

## Goals (minimal viable)

1. High-contrast color scheme for framebuffer UI
2. Shell-readable status (no color dependency)
3. Consistent version/identity strings
4. Keyboard-first shell (GUI mouse optional)

## Commands

| Command | Effect |
|---------|--------|
| `a11y` | Report high-contrast flag |
| `a11y on` | Enable high contrast |
| `a11y off` | Default palette |

## Palette

| Role | Default (Tokyo Night) | High contrast |
|------|----------------------|---------------|
| Background | `#1A1B26` | `#000000` |
| Text | `#C0CAF5` | `#FFFFFF` |
| Accent | `#9ECE6A` | `#FFFF00` |
| Warn | `#E0AF68` | `#FF8800` |
| Title | `#7AA2F7` | `#00FFFF` |

## Limits

True screen-reader support needs a speech layer and focus model beyond
the current hobby GUI. Phase Z provides **visual** accessibility only.
