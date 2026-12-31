# Limewash: notes for AI agents

Old limewash, or whitewash, for Blender and Cycles: brushed on, yellowed and flaking off wood, stone and plaster. There are no models here. `README.md` explains it to people.

**Read the [shared guide](https://github.com/StoryUniverseStudio/asset-format/blob/main/AGENT_GUIDE.md) first.** It covers getting, linking, changing and releasing any of our assets. This file covers only what is special about this one.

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

The script is `limewash/make.py` in [Asset authoring](https://github.com/StoryUniverseStudio/asset-authoring). Change it there, make the Blender file again with its `build.py`, then follow the shared guide. Look at it close up and from a few metres away.
