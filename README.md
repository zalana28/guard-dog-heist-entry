# World's Worst Guard Dog: The Snack Heist

[![make.fun bounty](https://make.fun/badge/u-ikancesi-world-s-worst-guard-dog-the-snack-heist-525e4e1a.svg)](https://make.fun/bounty/u-ikancesi-world-s-worst-guard-dog-the-snack-heist-525e4e1a)
![rank](https://make.fun/badge/u-ikancesi-world-s-worst-guard-dog-the-snack-heist-525e4e1a/zalana28/guard-dog-heist-entry/rank.svg)
![reward](https://make.fun/badge/u-ikancesi-world-s-worst-guard-dog-the-snack-heist-525e4e1a/zalana28/guard-dog-heist-entry/reward.svg)


Bounty: https://make.fun/bounty/u-ikancesi-world-s-worst-guard-dog-the-snack-heist-525e4e1a

A wordless comedic cartoon, drawn entirely in code: a dopey, overly
friendly guard dog — tiny tilted guard cap, huge grin, tongue lolling,
tail wagging — stands on its hind legs and proudly boosts a tiny masked
raccoon up to the cookie jar on the kitchen counter instead of stopping
it. The raccoon, cheeks stuffed, grabs another cookie while crumbs and
spilled cookies litter the counter. No words, captions, or lettering
anywhere; the joke reads purely from the staging and expressions.

## How to run

Requires Python 3 with Pillow (`pip install Pillow`).

```bash
python3 main.py
```

This writes a deterministic 1024×1024 PNG to `/output/entry.png`
(the program creates `/output` if needed). The scene is drawn with
Pillow shapes at 2× resolution and downscaled for smooth edges;
there is no randomness, so every run produces identical bytes.

## Files

- `main.py` — the whole program; draws the scene and writes the PNG.
- `entry.png` — a rendered copy of the output for preview.
- `NOTES.md` — scene rationale and output specs.
- `LICENSE` — MIT.