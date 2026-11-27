# Dormie artwork assets

P6-02 artwork is authored as local SVG using Python's standard library by `scripts/create_assets.py`. Regenerate all project artwork from the independent repository root with:

```bash
python scripts/create_assets.py
```

The generated artwork is original geometric pixel art. SVG `viewBox` dimensions and `shape-rendering="crispEdges"` keep sprites crisp when the responsive CSS scales them. The SVGs contain decoration only; text, controls, resident names and application content remain live HTML.

| Asset | ViewBox | Intended use |
|---|---:|---|
| `app/static/assets/resident-0.svg` … `resident-3.svg` | 64 × 142 each | Four full-body resident carousel, profile and welcome sprites; transparent background |
| `app/static/assets/dorm-room.svg` | 480 × 290 | Desktop dashboard dorm interior; background scenery behind the interactive carousel |
| `app/static/assets/welcome-room.svg` | 356 × 340 | Welcome and authentication illustration, with a matching isometric room vignette |
| `app/static/assets/house.svg` | 32 × 32 | Dormie mark and favicon |

Resident artwork uses one consistent outline, pixel scale, light direction and earthy palette, with varied skin tones, hair, clothing colors and small outfit details. `app/static/app.js` maps residents deterministically with `(resident_id - 1) % 4`; new residents use one of these existing sprites without a new database field, network request or avatar customization state.

The generator and original SVG assets are MIT licensed; see `app/static/assets/LICENSE.md`. Supplied UI references are not used as app backgrounds and remain separately stored as reference material.

## P6-02 capture set

The browser harness writes current screenshots to `artifacts/` (ignored by Git): `welcome-desktop.png`, `welcome-mobile.png`, `desktop-closed.png`, `desktop-open.png`, `mobile-closed.png`, and `mobile-open.png`. The harness uses 1440 × 900 desktop and 390 × 844 mobile viewport captures. Use `python scripts/browser_check.py` to refresh them.

