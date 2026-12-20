# Notes

## Scene rationale

The gag has to read with zero words, so the staging does all the work:

- **The dog is the joke's engine.** Oversized, front and center, standing
  on its hind legs like a person. The too-small tilted guard cap with a
  star badge (no lettering) says "guard" instantly, while everything
  else says the opposite: huge open grin with buck teeth, tongue
  lolling out, raised brows, eyes glancing up at the thief with pride,
  rosy cheeks, floating hearts, and tail-wag motion arcs.
- **The help is physical, not implied.** Both front paws form a platform
  directly under the raccoon's feet — the dog is literally boosting the
  intruder up to counter height. That one contact point sells
  "helping instead of guarding" at a glance.
- **The raccoon is a classic tiny thief.** Bandit mask, striped tail
  curling up, stuffed bulging cheeks, a cookie clutched to its chest,
  another cookie poking from its grin, and one arm stretched into the
  open cookie jar grabbing the next one.
- **The crime scene.** Open glass cookie jar with the red lid off on the
  counter, spilled cookies and crumbs across the wooden countertop,
  teal kitchen cabinets above and below, hanging utensils, warm cream
  tile wall. Flat cartoon style, bold warm-brown outlines, warm palette.

Original characters, drawn entirely with vector shapes (ellipses,
polygons, thick polylines, rotated ellipses) at 2× and box-downscaled
for smooth edges. No text, captions, speech bubbles, or lettering
anywhere in the image.

**Stdlib fix (2026-12-20):** the first submission's dev grade failed
because the sandbox python3.13 has no Pillow. `main.py` was rewritten
stdlib-only (`math`, `os`, `struct`, `zlib`): it carries its own
scanline-span rasterizer (ellipse / rounded-rect / polygon fills,
thick polylines from quads + joint discs, arcs, rotated ellipses) and
its own PNG encoder (zlib + CRC chunks). Same scene, coordinates, and
palette as the Pillow version; renders in ~1.7s.

## Output specs

- File: `/output/entry.png` (copy in this directory as `entry.png`,
  byte-identical to program output)
- Dimensions: 1024×1024 px
- Format: PNG (RGB)
- Size: 54,889 bytes (~0.05 MiB, under the 1 MiB cap)
- Deterministic: no randomness; verified byte-identical across reruns
  (md5 `71eaef43387f2ca7776cecd9e5b27afc`)

## Competition

- `u-ikancesi-world-s-worst-guard-dog-the-snack-heist-525e4e1a`
  ("World's Worst Guard Dog: The Snack Heist", $2 top 5,
  deadline 2026-12-20T22:05Z)
