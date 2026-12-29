# Limewash: notes for AI agents

Old limewash, or whitewash, for Blender and Cycles: brushed on, yellowed and flaking off wood, stone and plaster. There are no models here. `README.md` explains it to people. This file covers what you need to use or change it.

## Use it from Python

```python
import bpy

with bpy.data.libraries.load("Limewash.blend", link=True, relative=False) as (src, dst):
    dst.materials = ['Limewash', 'Limewashed pine', 'Limewashed pine end grain', 'Limewashed stone']
material = dst.materials[0]
```

## What to rely on

- **Materials:** **Limewash**, **Limewashed pine**, **Limewashed pine end grain**, **Limewashed stone**. The names are the same in every file.
- **UVs:** it reads a UV map called `UVMap`, where 1 unit is 1 metre.
- **Optional point attributes, 0 to 1:** `wear`, `cavity`, `grime`, `soot`.
- **Node groups:** `Limewash coat` is the paint. `Varied grain` shuffles the pine and places its knots one by one, and its **Knots** input sets how many.
- **Variation comes from Object Info > Random,** so it changes if an object is renamed.
- **The pictures are linked** from the repositories under `open` in `asset.json`. Keep those folders beside this one.

## Change it

1. Edit `source/build.py`. It makes every file here, so don't edit the `.blend` files by hand.
2. Get what it needs with `asset_tool.py fetch limewash --build`, then rebuild:
   ```
   blender -b --factory-startup --python-exit-code 1 -P source/build.py
   ```
3. Test it on a model, close up and from a few metres away.

- Keep the material and attribute names the same, because other scenes use them by name.

## Rules for changes

- Keep everything CC0. Only add textures or models that are CC0 themselves, and link each one in the readme.
- Say in the readme that AI was used, and name the model.
- Don't put personal details, private project names or folder paths in any file. Blender writes your folder path into every `.blend` it saves, so search the uncompressed file for it before committing.
- Keep each file under 100 MB, which is GitHub's limit.
- Add a line to **Versions** in the readme, change `version` in `asset.json`, and tag the release to match.
- Keep the rest of `asset.json` true. After a rebuild, set each dependency to the version you built with. If you add or remove a texture, change `sources`.
