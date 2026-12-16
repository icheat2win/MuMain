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
