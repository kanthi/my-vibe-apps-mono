# Tanix triad mark

The chosen Tanix mark: three Ts made of unit cubes on the isometric grid, turning round an empty centre.

It is applied to the system by `src/tanix_assets.py` (logo, wallpapers, boot splash images in `modules/tanix/assets/`); see `docs/branding.md`.

## Files

- `mark/`: the mark alone, tight viewBox. Each colourway is three merged paths, one per face direction, so there are no seams at any size.
  - `ember`, `blue`, `crimson`, `gold`: full colour.
  - `line`, `line-white`: outline drawing.
  - `mono-ink`, `mono-white`: one colour, with the faces separated by knocked-out lines.
  - `solid-ink`, `solid-white`: silhouette, for stamps, embossing and the smallest sizes.
- `app/`: rounded tiles (SVG plus 1024/512/180 PNG) and a favicon (SVG, 16/32/48/64 PNG, `favicon.ico`).
- `motion/`: animated SVG (SMIL).
  - `spin-*`: the mark turns 120° and its shading follows, so the loop is seamless.
  - `glow-ember`: the mark stays still while the light moves round it.
  - Both are candidates for the boot splash.
- `lockups/`: mark plus TANIX wordmark, horizontal (`h-*`) and stacked (`s-*`).
- `size-test.png`: the mark from 16 to 128 px.

## Regenerate

```bash
python3 src/triad.py .
```

This rewrites the SVGs only. The PNG exports were made with headless Chrome and Pillow and aren't scripted here.

- `src/iso.py`: voxel helpers.
- `src/isomerge.py`: splits faces into isometric lattice triangles and traces merged outlines.
- `src/triad.py`: geometry, colours and the outputs.
- `src/tanix_assets.py`: writes the triad into `modules/tanix/assets/` in the system's blue ("frost") colours. Run from `apps/tanix`: `python3 branding/triad/src/tanix_assets.py .`

## Colours

| Name | Top | Left | Right |
| --- | --- | --- | --- |
| Ember | #FFD98A → #FF9A3C | #FF7A1A → #F0306E | #3F1670 |
| Blue | #C9D8FF | #6A9BFF → #3D6BEA | #1A379E |

Backgrounds: deep violet #1B0B33, navy #0A1030, ink #15171C, paper #F5F3EE.
