# Kiroween Invitation Generator

## Project Overview
A Tkinter desktop app that lets users design a Halloween party invitation and export it as an SVG file.

## Entry Point
`main1.py` — single-file app, no package structure.

## Stack
- Python 3, standard library only (tkinter, xml.etree.ElementTree, pathlib, random)
- No external dependencies, no requirements.txt

## Architecture
- One class: `KiroweenInvitationGenerator` handles UI, canvas drawing, SVG export, and animations.
- UI splits into a left form panel and a right live-preview canvas (600×800 logical units, scales to window size).
- SVG export reproduces the preview at fixed 600×800 via `build_svg()`.

## Themes
Three named themes in the `THEMES` dict: `Midnight Moon`, `Blood Moon`, `Harvest Night`.
Each theme has: `top`, `bottom`, `accent`, `moon`, `glow` color keys.

## Key Conventions
- Do NOT rename `main1.py` or change the entry point.
- Drawing helpers use a `point(x, y)` closure that maps logical coords to canvas pixels.
- Scene shapes are described as dicts (kind, points/coords, fill, stroke, width) and rendered by `draw_scene_shapes()` / `append_svg_scene()` — add new shapes through these pipelines.
- Decorations (pumpkins, bats, spiders, crows) are stored in `self.decorations` and are draggable; keep that dict structure intact.
- The canvas redraws on every keystroke via `schedule_preview()` / `draw_preview()` — keep drawing code fast and stateless.
