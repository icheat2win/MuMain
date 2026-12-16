# Lorencia blue-hour preview

This developer-only candidate changes Lorencia (map 0) only: cooler baked shade,
a softer bloom halo and existing warm local lights. The minimum figure light is
kept above stock Enhanced to preserve readability. No additional render passes
or higher shadow resolution are requested; native appearance and frame times
still need checking.

In a disposable development fixture on Vulkan:

1. Copy the candidate JSON into `Data/Render/Candidates/lorencia-blue-hour/Look.json`.
   Do not overwrite the shipped profile in `Data/Render/Look.json`.
2. In Lorencia, enter `$look enhanced` then `$look preview authoring`. Compare
   `$look load` (shipped) with `$look load lorencia-blue-hour` at the same camera
   angle, near the town's stone walls and by a torch. Check NPCs, terrain, spell
   glare and frame times, and compare a second map for unchanged lighting.
3. Restore with `$look load` and `$look preview player`, and select the look
   the fixture used before. Do not use `$look save`.

## Independent wall material pilot

The optional pilot contains one original procedural ashlar texture at native
128×128 resolution; no source texture, geometry, roof or cobblestone changes
are included. The Lorencia `StoneMuWall01`–`04` and `HouseEtc01/02` BMDs
reference `c_wall04.jpg`, which resolves to `Object1/c_wall04.OZJ`. Check
corners, UV orientation and lighting in-game before expanding the pack.

Copy the `lorencia-ashlar-preview` folder next to this document into the
disposable fixture's `Data/TexturePacks/`. Under Options → Interface →
Texture Pack choose **lorencia-ashlar-preview**, then restart. Compare by
reselecting the original pack and restarting. The pack switch and lighting
are independent: if selected, the pack replaces this one material even in
Classic. **Original** plus Classic restores the stock appearance. This pilot
is outside shipped data, so it isn't installed automatically.

Regenerate the original asset from this folder, with Python and Pillow:

```sh
python3 make_ashlar.py lorencia-ashlar-preview/Object1/c_wall04.OZJ
```

## Independent blue-hour colour grade

The optional `grading-preview/World1.png` is an original 32³ lookup table for
Lorencia only. Neither this table nor the ashlar pilot is shipped. Deep and
lower midtones shift towards slate blue, while blacks, bright highlights and
warm torch colours are protected. The generator checks every cube point and
the quantized PNG rows for luminance increases and highlight changes.

Isolate the grade before combining it with the lighting or stone:

1. Back up or note the absence of the fixture's `Data/Grading/World1.png`.
   Keep **Enhanced**, **Bloom and colour grading** on, with default 100%
   grading strength and authoring preview, and keep the shipped look and
   stock texture pack. Capture the baseline at the same camera and location.
2. Copy the preview PNG to `Data/Grading/World1.png` in the fixture only.
   Re-enter Lorencia from another map or restart the client: the LUT loads
   on map entry, not on `$look load`. Confirm the `render` log reports the
   loaded map-0 table. Capture the same camera, position and graphics settings.
3. Compare shadows, bright torch pools and NPC silhouettes before separately
   trying the lighting candidate and texture. Restore by replacing the backed
   up file (or removing the test file if originally absent), then re-enter or
   restart again.

From the repository root, regenerate with stock Python (no input art):

```sh
python3 docs/previews/lorencia-blue-hour/make_blue_hour_lut.py \
  docs/previews/lorencia-blue-hour/grading-preview/World1.png
```

### Weathered wall v2

The `lorencia-ashlar-v2` folder is an alternative pack, not a second file to
combine with v1. It replaces the same single `Object1/c_wall04.OZJ` at 128×128.
The v2 tile keeps the staggered four-course layout while varying joints, softening
mortar contrast and adding broader mineral colour and finer diffuse texture.
It uses no extracted artwork. Inspect the same fountain trim and stone walls
with the same lighting, camera and LUT setting; switch between v1 and v2 under
Texture Pack and restart between captures. Neither variant edits the water,
terrain, roof textures or geometry.

Regenerate from this folder with Pillow installed:

```sh
python3 make_ashlar_v2.py lorencia-ashlar-v2/Object1/c_wall04.OZJ
```

## Independent Lorencia paving v1

The optional **lorencia-paving-v1** pack contains just one original texture:
`World1/TileGround02.OZJ`, at its native 128×128 size. The client maps
Lorencia's `World1/EncTerrain1.map` base terrain slot 3 to that file. It is the
base under both fountain comparison points (130,125 and 135,128) and 1,866
terrain cells across the map, so this is not a fountain-only override.
The terrain's `TileGround01.OZJ` blend, wall and roof materials, geometry,
water and other maps are untouched.

The stones are irregular slate-grey blocks with soft joints and subdued
earth tones, generated without source art. The separate `paving-v1-mosaic.png`
shows the decoded asset repeated 2×2; do not copy it to the game. The generator
verifies the continuous wrap at each border. For native A/B, use the same
camera and lighting at both fountain points and a road further away, start
with **Original** textures, switch only to the **lorencia-paving-v1** pack
under Options → Interface → Texture Pack and restart. For rollback, select
**Original** and restart.

Regenerate from this folder with Pillow installed:

```sh
python3 make_paving_v1.py lorencia-paving-v1/World1/TileGround02.OZJ \
  --mosaic paving-v1-mosaic.png
```

### Medieval setts v2

The independent **lorencia-paving-v2** pack replaces only the same verified
`World1/TileGround02.OZJ` base texture as v1 (native 128×128; 1,866 cells).
It swaps the small polygon pattern for four irregular staggered courses of
larger, softly worn rectangular and trapezoidal setts. Faint earthy mortar and
subtle mineral variation soften the joints without a fake directional shadow.
Keep texture packs separate, and compare **Original**, v1 and v2 under the
same camera and LUT in the disposable fixture, restarting between switches.
`paving-v2-mosaic.png` is the decoded tile repeated 2×2, not a game asset.

```sh
python3 make_paving_v2.py lorencia-paving-v2/World1/TileGround02.OZJ \
  --mosaic paving-v2-mosaic.png
```
