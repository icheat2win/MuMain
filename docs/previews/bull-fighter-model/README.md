# Bull Fighter model pilot

`BullFighter-blockout.obj` is original geometry: a broad iron-armour silhouette, low head, short upward horns, plated shoulders, and separate gauntlets and greaves. It is a design preview, not production art. The blockout has 626 positions and 1,184 triangles. Units are metres, Y up. Import it in Blender with Y as up; preview the silhouette with a neutral matcap before adding surface detail. No texture, rig, animation or replacement in shipped data is included.

## What to preserve

Keep the existing monster legible at gameplay zoom, retain scale and ground contact after fitting, and leave the OpenMU model ID, hit timing, action length, and gameplay behavior intact. Armour should read through shape and edge highlights, not added glow.

## Integration gate

1. Compare front, three-quarter, and actual in-game camera at the same scale before sculpting. Refine the forms, then unwrap, bake original texture maps, and prepare cheaper LODs if the crowd benchmark needs them.
2. Fit and weight the mesh to the Bull Fighter's existing joints. Use the original rig hierarchy and action timing; retarget the documented clips. The [MuMain GLB loader contract](https://github.com/Mutizens/MuMain/blob/main/docs/glb-models.md) describes the GLB 2.0 format, joint names, weights, images, tangents, and LODs. The repository has an existing Bull Fighter test fixture for checking compatibility, not a new artwork source.
3. Put the rigged result in a developer overlay and register only the verified Bull Fighter model ID. Never overwrite shipped assets. Verify the client log actually selects the GLB and that removing the overlay restores BMD.
4. Capture stock and pilot with the same lighting and camera. Check idle, movement, attack timing, hit/death animation, contact shadows, equipment/hand positions where applicable, and frame-time percentiles in crowds. Test Forge Light separately before combining. Character/equipment/world prop integration is a later scope; this loader contract only establishes monster support.

The OBJ has valid triangle index references. Runtime loading, visual appearance, rigging and animation are not yet verified.
