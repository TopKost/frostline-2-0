# Phase 00.3: explorer scale and terrain test

**Verdict: not approved.** The 40×56 explorer is a real improvement over 32×48. The terrain still reads as procedural placeholder art, and the brief says to report that rather than claim completion. The conifer and arch are kept as they were.

## 1. Explorer: 32×48 vs 40×56

Source: the approved explorer concept (`art_source/phase002/source_concepts/01_Winter_Explorer_CONCEPT.png`), processed directly. The 40×56 is not an enlargement of the 32×48.

Method ("mode downscale", [tools/art/process_phase003.py](../../tools/art/process_phase003.py)):
1. Threshold alpha (≥128 → opaque, else transparent) and crop to the figure.
2. Quantise the figure to 28 colours (median cut, no dither).
3. Scale uniformly to the target height (56 px or 48 px).
4. Each output pixel takes the most frequent colour in its source block, which keeps colours crisp instead of blending them.
5. Place centred in the canvas. Validator: 24 colours, no semi-transparent pixels, centred within 0.5 px.

Comparison: `docs/phase003/review/explorer_32x48_vs_40x56_x6.png` (6× nearest).

| Element | 32×48 (Phase 00.2, box) | 40×56 (Phase 00.3, mode) |
|---|---|---|
| Blue hood and coat | Readable, colours blended | Readable, separated |
| Red scarf | Readable | Readable, clearer |
| Brown backpack and bedroll | Backpack readable, bedroll unclear | Backpack readable, log top visible |
| Fur lining | Fur reads as white edges | Fur reads as white edges, clearer |
| Face | Lost, the figure reads as a dark head | Eyes and face visible at native size, still small |
| Snowflake emblem on the sleeve | Lost | Lost |
| Proportions and silhouette | Kept | Kept |

**Still lost at 40×56:** the snowflake emblem, the belt detail, the fine fur texture, and the crisp facial features of the concept. The figure is more legible, but it is not a faithful pixel-art character. It is a reduction of the concept. Hand correction in LibreSprite would be needed to restore the detail.

## 2. Terrain sample: not passed

Method: colours are sampled from the arch concept's sunlit and shadowed snow (4 tones). The variation is a low-frequency field, ordered-dithered into those tones. Shadows are dithered ellipses under each sprite. The path is a band with a dithered edge. Rocks and berry bushes are small crops from the conifer concept's base.

Engine screenshot: `docs/phase003/review/native_640x360_x3.png` (3×). Native: `docs/phase003/screens/phase003_native_640x360.png`.

Failures, against the brief:
- **Looks procedural.** The dithered blobs read as halftone wallpaper, and they repeat across the whole frame. This is the look the brief rules out.
- **Path does not read as a walkable path.** It is a bright curved arc across the bottom edge, and it looks more like a bridge or ramp.
- **Shadows read as blue ovals**, not soft, pixel-consistent contact shadows.
- **Bushes are stick-like.** They look like the rejected vegetation.
- **Rocks are too small** to add anything to the scene.
- **Colour direction is partly right.** The snow tones come from the concept. The overall look is still flat and cold.
- **Repetition** is not obvious, but that is because the pattern is so uniform that there is nothing to repeat.

**Not achievable here:** I can't paint terrain by hand, and the concept has no snow area large enough to cover 640×360 at the right pixel density. So the terrain has to be built procedurally, and that is what fails.

## 3. Preserved assets

- Conifer (80×112) and arch (128×112): kept as in Phase 00.2. No corrections were made. Their silhouettes are unchanged.
- The validator passes both for structure. Their colour count is 31 and 31, within the 32-colour limit.

## 4. Visual test

- Scene: `scenes/visual_test/phase002_visual_test_640.tscn` (the existing isolated 640×360 scene, updated in place). It is not the main startup scene.
- Capture: real engine output from the scene's SubViewport at 640×360. The 3× version is nearest-neighbour.
- Contact sheet: `docs/phase003/review/contact_sheet_terrain_assets.png`. It shows the conifer, arch, 40×56 explorer, rocks, bushes, and a half-size terrain.
- Consistency: the explorer, conifer and arch share a palette and pixel density. The terrain's dither and shadows don't match the sprites' outline-and-shade style, so the scene doesn't read as one consistent set.

## 5. Known limitations

- The explorer and props are reductions of concept renders, not hand-drawn pixel art.
- The terrain is procedural, and no hand-painted terrain has been made.
- The 32×48 explorer is the box-downscale version from Phase 00.2. The 32×48 mode version is included for a fair comparison of method only.
- The terrain's opaque background gives the validator a "corner not transparent" warning. That's expected for a ground plate, and it is not a defect.

## Files

- Explorers (candidates): `assets/candidates/phase003/native/explorer_40x56.png`, `explorer_32x48_modedown.png`
- Props: `assets/candidates/phase003/native/rock_snow_a.png`, `rock_snow_b.png`, `berry_bush_a.png`, `berry_bush_b.png`
- Terrain: `assets/candidates/phase003/native/terrain_snow_640x360.png`
- Processing: `tools/art/process_phase003.py`
- Review sheets: `tools/art/make_phase003_review.py`
- Validation: `docs/phase003/validation/`
- Previews and screenshots: `docs/phase003/review/`, `docs/phase003/screens/`
