# Pixel Empire Wiki

Open-source community wiki, **interactive Passive Tree planner** and **build simulator** for the Roblox game *Pixel Empire*.

🌐 Live site: https://needsleepz.github.io/PixelEmpire/

## What's inside
| Section | Status |
|---|---|
| Passive Tree (593 nodes laid out from the 2026-11-30 captures, links, planner, shareable builds; bottom half still to re-capture) | ✅ |
| Ascendancy (12 ascendancies × 12 nodes) | ✅ |
| Races, Achievements, Maps, Stats, Levels | 🚧 being collected |
| Monsters, Runes, Items, Pets | 🚧 unlocked by playing |
| Build simulator | 🚧 formulas being measured |

## How the data is collected
Everything is read from the live game UI — no file extraction, no exploits:

1. `tools/tiplogger.py` watches the screen and saves every tooltip that appears while hovering nodes.
2. `tools/tile3.py` + `tools/register.py` capture each view of the tree and register it (SIFT + RANSAC) into one global coordinate system.
3. `tools/build_tree.py` OCRs the tooltips (Windows OCR) and `tools/edges.py` detects the links between nodes.

Data lives in [`data/`](data) as plain JSON — corrections via pull request are very welcome.

## Run locally
```
python -m http.server 8765
```
then open http://localhost:8765.

## License
Code: MIT. Game names, text and numbers belong to the Pixel Empire developers; this is a fan project.
