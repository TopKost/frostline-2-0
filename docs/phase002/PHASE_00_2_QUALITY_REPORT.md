# Phase 00.2: native conversion and isolated 640×360 visual test

**Verdict: the visual test does NOT pass the quality gate.** The conifer and the arch are the closest honest candidates. The explorer is not acceptable at 32×48. The test scene's ground is an empty placeholder. Nothing here is production-ready, and the main scene is unchanged.

## Source material and what it actually is

From `FROSTLINE_2_0_Art_Review_Pack.zip` (README: "high-resolution rendered references, NOT 32x48, 80x112 or 128x112 production sprites"):

| File | Size | Alpha (measured) | Pixel grid |
|---|---|---|---|
| 01 Winter Explorer | 1536×1024 | 81% fully transparent; figure alpha 252–253; halo haze at alpha 1–2 | None |
| 02 Snowy Conifer | 1059×1486 | 54% transparent; 46% partial alpha; blue fringe at edges | None |
| 03 Stone Arch | 1341×1173 | 42% transparent; 58% partial alpha; blue/cyan fringe | None |

Measured findings:
- **No true native pixel grid.** For block sizes 2–16 px, intra-block colour variance falls at every size, so there is no clean cluster size to recover. The concepts can't be "de-scaled" back to a native grid. Every reduction is a resample, and detail is lost.
- **Alpha is soft.** Figure pixels sit at alpha 252–253 and halo haze at 1–2, so a hard threshold is needed.
- **Blue fringe** from matting sits on the conifer and arch edges (1,108 and 4,161 pixels removed).
- The concepts use 138–146 colours (quantised). Output palettes are limited to 24–32 colours per sprite.

## Processing method (exact)

Script: [tools/art/process_concepts.py](../../tools/art/process_concepts.py). Log: `assets/candidates/phase002/processing_log.json`.

1. Copy the original concept to `art_source/phase002/source_concepts/` (kept unmodified).
2. Hard-threshold alpha: ≥128 becomes 255, otherwise 0.
3. Remove blue fringe: opaque pixels touching transparency where blue − red > 60 and blue > 150.
4. Crop to the opaque bounding box.
5. Area-average (box filter) to the target height with **uniform** scale. Width is set by the aspect ratio. Explorer: 30×48 (in a 32×48 canvas). Conifer: 72×112 (in an 80×112 canvas). Arch: 128×112 (exact).
6. Median-cut colour quantisation, no dithering: 24 colours (explorer), 32 (conifer, arch).
7. Re-threshold alpha on coverage (≥50% of the source block must be opaque).
8. Remove stray opaque islands of 4 px or fewer (4-connected).

No shapes were drawn. Every output pixel comes from the concept, and nothing was hand-corrected in LibreSprite. **Manual pixel correction has not been done**, and it's the step that would most improve these candidates.

## Validation results

Validator: [tools/art/validate_sprite.py](../../tools/art/validate_sprite.py). Reports: `docs/phase002/previews/`.

| Sprite | Size | Transparent corners | Semi-transparent px | Distinct colours | Centre offset | Opaque islands | Stray islands |
|---|---|---|---|---|---|---|---|
| Explorer | 32×48 | yes | 0 | 23 | 0.0 px | 1 | 0 (1 removed) |
| Conifer | 80×112 | yes | 0 | 31 | 0.0 px | 1 | 0 (7 removed) |
| Arch | 128×112 | yes | 0 | 31 | 0.0 px | 1 | 0 (2 removed) |

Counts from the fragment check in `docs/phase002/review/fragment_check.txt` (before removal, the explorer had 1 stray island, the conifer 7 and the arch 2). The validator checks structure only. The colour count is not a quality score.

## Visual evaluation

Engine capture: `docs/phase002/screens/phase002_native_640x360.png` (real 640×360 render from the SubViewport). 3× nearest-neighbour: `docs/phase002/review/native_640x360_x3.png`. Concept vs native: `docs/phase002/review/concept_vs_native_comparison.png`.

**Arch (128×112): closest to the concept.** Silhouette, arch curve, snow caps and weathered stone all read at native size. Weaknesses: the cyan rune is dimmer and smaller than in the concept, the rubble is simplified, and the right pillar loses its detail.

**Conifer (80×112): readable and faithful in silhouette.** Snow sits on the branches as in the concept. Weaknesses: the branch structure is simpler, the trunk is more reddish than the concept's dark brown, and the base snow mound is coarse.

**Explorer (32×48): fails the gate.** The silhouette holds and the red scarf reads. The face, hood fur, snowflake emblem and belt detail are lost. At this size the figure reads as a dark blob. A 32×48 canvas cannot carry the concept's detail, and the quality is below the owner's bar for characters.

**Ground: empty placeholder.** The flat snow plane with a hard band at the bottom is the empty-background problem the owner rejected. It is labelled as a placeholder, and it doesn't reflect the final ground art.

**Overall: not a polished winter-fantasy pixel-art scene.** It is a faithful reduction of the concepts, but it is not better than the rejected prototype in composition. The conifer and arch show the right direction. The explorer and the ground don't.

## Resolution implications (640×360)

- At 640×360 and 3×, the display is 1920×1080. The explorer is 48 px tall, about 13% of the screen height. The conifer (112 px) is 2.3× the explorer, and the arch is about the same height as the conifer.
- The explorer's detail budget is the limit. A 32×48 figure has about 1,500 pixels in total. The concept's explorer has far more detail than that, and the test confirms the loss.
- **Recommendation to test next (not built):** keep 640×360 and raise the explorer to about 40×56 (17% taller). That gives the face and emblem more room, at the cost of a larger character relative to the world (the conifer-to-explorer ratio goes from 2.3:1 to 2.0:1). Owner approval is needed before any new art is drawn.

## Known limitations

- Downscaled concepts, not hand-drawn native art. Detail is lost in every reduction.
- No LibreSprite pixel correction has been applied. LibreSprite is installed and verified (see the earlier workflow report), but its manual step is not done here.
- The ground is a flat placeholder.
- The cyan runes are dimmer after quantisation.
- The palettes are quantised to 24–32 colours and were not hand-authored.

## Files

- Source (unmodified): `art_source/phase002/source_concepts/*.png`
- Candidates (processed): `assets/candidates/phase002/native/{explorer,conifer,arch}_native.png`
- Test ground (placeholder): `assets/candidates/phase002/native/ground_placeholder_640x360.png`
- Isolated scene: `scenes/visual_test/phase002_visual_test_640.tscn`
- Capture script: `tests/visual_test/phase002_capture.gd`
- Tools: `tools/art/process_concepts.py`, `tools/art/validate_sprite.py`, `tools/art/make_test_ground.py`, `tools/art/make_phase002_review.py`
