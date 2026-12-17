# Driftboard

A hands-free, auto-scrolling wall of curated Pinterest pins.

- `feeds.txt`: the boards and profiles to pull (via Pinterest's public RSS feeds, which have no promoted pins).
- `filters.json`: drops shop and sale spam, affiliate links, duplicates and image-less pins.
- `.github/workflows/pins.yml`: refreshes `docs/pins.json` every 5 minutes and deploys to GitHub Pages.

Controls: Space pauses, ↑/↓ change speed, Z hides the toolbar, and hovering over a pin holds it.
