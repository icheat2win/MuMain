# Lorencia Forge Light: rendering pilot

Developer-only art-direction test, based on the current upstream look. This is not a new renderer, texture pack or shipped preset. The candidate overrides Lorencia (map 0) only; shipped Classic, Enhanced, HUD and all other map settings are left unchanged.

## Visual target

- Neutral slate shadows, no blue cast over skin, stone or armour.
- Existing torch and spell light should remain warm and legible, with a tighter halo.
- More definition at wall bases and paving edges; no crushed black or glossy stone.
- Character silhouette, enemies and pickups must remain clear at normal gameplay zoom.

## Run the comparison

1. Use a disposable Windows fixture. Copy the adjacent file to `Data/Render/Candidates/lorencia-forge-light/Look.json` there, not to the shipped Look.json. Use the same stock textures and grading files on both sides; do not install the older Blue Hour LUT.
2. In Lorencia capture two fixed cameras, at the fountain (130,125) and by a torch. Record resolution, renderer, quality options and camera before changing anything. Capture stock Enhanced with `$look enhanced`, `$look preview authoring` and `$look load`; then use `$look load lorencia-forge-light` and repeat exactly. Also check the same candidate against stock Enhanced in Noria. Disable VSync for timings only.
3. Save native before/after screenshots and a short movement/combat capture. For each profile record three runs of at least 300 steady frames and compare median and 95th-percentile frame times. Do not advance if the character or combat cues become harder to read, Noria changes, or P95 frame time regresses more than 5% on the test PC.
4. Restore with `$look load`, `$look preview player`. Do not save an authoring override.

## Rollout, if the pilot passes

Add original materials to one wall and one paving surface, compare each independently, then test lighting in an outdoor map and a dungeon before grouping map profiles by lighting environment. Treat characters, water and spell effects as separate passes. Keep Classic unchanged. Revisit renderer changes only if side-by-side tests establish an effect the current pipeline cannot deliver at the target frame time.

The JSON was checked against upstream for map scope and unchanged defaults. Native screenshots, gameplay and performance are still to be measured.
