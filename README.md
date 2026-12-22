# Pancho Pandesal free downloads site

Static site served by Cloudflare Pages from `main` (no build step on Cloudflare; git push = deploy).
Adapted from the Hangad site (rrebenque/hangad-site). Everything is generated from this repo:

- `src/`: Pancho art (scenes, faces, posted mood-post art), logo, fonts
- `tools/content.json`: card sets and verses, calendar lines, wall-art picks, cover lines, wallpaper groups
- `tools/posted.json`: posted mood lines (PM-) and joke lines (PP-) from the page

Build:

    python3 tools/render.py all && python3 tools/render_extra.py all      # cards, wallpapers, calendar, wall art, printables, covers -> _build/
    python3 tools/mockups.py         # drawn mockups -> _build/mockups/ (put photoreal ones in _build/mockups/photo/<key>.jpg)
    python3 tools/build_site.py      # pages, previews, downloads, zips, sitemap
    python3 tools/prune.py           # remove files no page links to

Needs Python 3 with Pillow. Every downloadable file carries facebook.com/PanchoPandesalPH.

Mockups: `pip install bpy` (Python 3.13), then `python tools/mockups3d.py` before build_site.py.
