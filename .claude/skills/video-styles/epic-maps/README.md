# Style "Epic maps + 3D battle" (saved 24 Dec 2026)

Approved look for short vertical history videos. First film: Waterloo 1815, 60 s, 1080x1920, 24 fps, Ukrainian voice.
Frames from the film are in `preview/`.

## Look

- Four steps: map of Europe with big arrows -> region with corps -> roads with marching columns -> 3D battle.
- Relief map, thick white-edged arrows with moving chevrons, blocks for units. France blue, Britain red, Prussia grey-blue, Russia green, Austria white.
- Battle: thousands of small 3D soldiers with flags, smoke, gun flashes, fallen men; warm grass fields.
- A small label with the number of men above every unit. The number falls as the unit loses men, with the loss in red. A side-by-side loss counter sits below.
- Commander cards with a portrait and infantry / cavalry / gun counts. Fewer cards (2-3) read better on a phone.
- White Oswald title at the top with a red date plate, large subtitles with the spoken word in yellow.
- Shots of 7-11 s, zoom cross-fade of 0.34 s.

## Layout for 1080x1920

Title y 60-200, top cards from y 215, action centred at y 850, bottom cards x 14-940 and above y 1500, subtitles at y 1592.

## Code

Working scripts, not a packaged tool. Set `VIDEO_ROOT` to a work folder and lay the files out as below.

| Work folder | Files | Role |
|---|---|---|
| `b3/` | `src/b3/lib.py` | basic shapes and materials used by `kit.py` |
| `mix/` | `maps/kit.py` | Blender helpers |
| `m2/` | rest of `src/maps/` | terrain, routes (`g2.py`), battle animation (`b4.py`), cards (`comp2.py`, `cards2.py`) |
| `m3/` | `src/film/` | timeline `tl.json`, scenes, final compositing (`film.py`), sound (`snd3.py`) |
| `w2/`, `ep1/` | `src/sound/snd2.py`, `src/sound/tts2.py` | synth music and effects, speech helper |

Not stored here because of size: elevation tiles and height arrays (`geo.py`, `maps.py` rebuild them), portraits (`dlp.sh` fetches them from Wikimedia Commons), Oswald and Playfair Display fonts in `new/fonts/`, Natural Earth country shapes (npm `world-atlas`), small icons in `w2/wa/`.

Order: `plate.py` for each map, `b4.py KEY .8 12 4 LENGTH 0:N:2` and `... meta` for each battle shot, `film.py p SECONDS` to preview, `film.py seg A B` in parallel parts, join with ffmpeg, add the sound.

## Lessons

- Battle frames cost 11-15 s each on 4 cores: render every second frame and make the others with optical flow.
- Render one frame beyond the end of each shot, the cross-fade needs it.
- Loss figures by minute are not known: mark them as approximate.
- Speech and image quotas run out: generate the voice first and check it.
