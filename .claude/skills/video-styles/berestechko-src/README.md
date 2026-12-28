# Code of the two Berestechko films

Working scripts, not a packaged tool. `VIDEO_ROOT` is an absolute path to a work folder.

## Work folder

1. Copy everything from this folder into `VIDEO_ROOT`.
2. From `../epic-maps/src/` copy: `b3/` -> `b3/`, `maps/kit.py` -> `mix/`, `maps/*` -> `m2/`, `film/*` -> `m3/`, `sound/snd2.py` -> `w2/`, `sound/tts2.py` -> `ep1/`.
3. `bv/` is a Python environment with `bpy` 5.3.1, numpy and scipy. The other scripts need numpy, scipy, opencv, Pillow and ffmpeg.
4. Fonts go to `st2/fo/`: Fira Sans Extra Condensed Black, Cormorant SC Bold, Cormorant Garamond Italic (variable, file name with `%5Bwght%5D`), Philosopher Bold (all in Google Fonts).

## Not stored here (size or other people's licence)

- `be/geo/w1650.geojson` from aourednik/historical-basemaps; `riv.geojson` and `rive.geojson` from Natural Earth (`ne_10m_rivers_lake_centerlines`, `ne_10m_rivers_europe`). Elevation tiles are fetched by `geo2.py`.
- Portraits in `be/art/` from Wikimedia Commons: `bog2` Anonymous_Bohdan_Khmelnytsky.jpg, `jan2` (copied to `jan`) Schultz_John_Casimir_Vasa.jpg or Bacciarelli_-_Jan_Kazimierz.jpeg (crop in `be/jan.json`), `isl` Іслям Герай.jpg.
- Models `*/mod.blend`: made by `mod.py` in each folder (`bv/bin/python f1/mod.py`).

## Order

1. In `be/`: `python3 geo2.py`, then `python3 be/tb2.py`. Models: `mod.py` in `be`, `kr`, `f1`, `f2`.
2. Voice: `python3 f1/tts.py f1 [v1 v2 ...]`, `python3 trim.py f1 1.04`, check with `asr.py`.
3. Stills used by the films: `be/sc.py`, `kr/sc.py`, `f1/scM.py` (`KEY scale samples threads`).
4. 3D frames, 12 per second: `bash pv.sh f1 "V:3" .2` for a preview, `bash all.sh a` and `bash all.sh b` for everything. Finished frames are skipped.
5. Montage: `python3 film.py p 2 17 27` in `f1/` or `f2/` gives a sheet `p.png`; `python3 film.py p 2` gives `one.png`.
6. `python3 snd.py f1`, `bash cmp.sh f1 "0 1 2 3"` and `"4 5 6 7"` in parallel, `bash mux.sh f1 NAME`.

Checked on 28 Dec 2026 from a copy of these files: previews of both films, the sound of `f1` and one Blender frame of each film. Rebuilding the models, maps and voice from nothing was not repeated.

## Lessons

- One 3D frame takes 7-9 s at half size on 4 cores; optical flow and sharpening make 24 fps at full size.
- Look at every scene inside the final montage, not only as a bare render: that is where cut titles and portraits over labels show up.
- Numbers of men are approximate and sources differ; dates are in the new style.
