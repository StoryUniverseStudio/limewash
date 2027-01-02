# Limewash

Old limewash, or whitewash, for Blender and Cycles: brushed on, yellowed and flaking off wood, stone and plaster.

This repository has materials only, with no models.

![Limewashed boards](images/preview.jpg)

## Files

| File | Textures |
|---|---|
| `Limewash.blend` | 8K, for close-ups |
| `Limewash - 4K.blend` | 4K, for normal shots |
| `Limewash - 1K.blend` | 1K, for backgrounds |

## What it needs

The pictures stay in [Pine wood](https://github.com/StoryUniverseStudio/wood-pine) and [Weathered stone](https://github.com/StoryUniverseStudio/stone-weathered), so those folders have to sit beside this one. This gets everything, at the right versions:

```
git clone https://github.com/StoryUniverseStudio/asset-format
git clone https://github.com/StoryUniverseStudio/limewash
python3 asset-format/asset_tool.py fetch limewash
```

## How to use it

1. Link or append the material you want:

| Material | For |
|---|---|
| **Limewash** | Smooth walls and plaster |
| **Limewashed pine** | Boards |
| **Limewashed pine end grain** | Cut ends of boards |
| **Limewashed stone** | Rough stone |

2. Give your model a UV map called `UVMap`, scaled so that 1 UV unit is 1 metre.

**To paint something else,** append the node group **Limewash coat** and put it between your own textures and the Principled BSDF. It has settings for **Coverage**, **Thickness**, **Brush marks**, **Flaking** and **Age**.

**Every object is painted differently,** even copies of the same model. The pine is shuffled too, so its knots don't line up from board to board. [Wooden board](https://github.com/StoryUniverseStudio/wooden-board) already has the right UVs.

![Limewash on plaster, and on rough stone](images/stone.jpg)

### Optional: wear and dirt

If your model has these point attributes, from 0 to 1, the material responds to them. Without them, it looks clean.

| Attribute | Shows |
|---|---|
| `wear` | Rubbed places |
| `cavity` | Dark cracks and joints |
| `grime` | Dirt |
| `soot` | Smoke stains |

**To change its colour,** append it, open the **Limewash coat** group and change the node labelled **Limewash colour**.

Made and tested in Blender 5.3 with Cycles. Older versions haven't been tested.

## Changing the design

You don't need any scripts to use this. The one that makes the Blender file is in [Asset authoring](https://github.com/StoryUniverseStudio/asset-authoring), with those for our other assets.

Notes for AI agents are in [AGENTS.md](AGENTS.md). The version and other details are in [asset.json](asset.json), in a [format](https://github.com/StoryUniverseStudio/asset-format) that programs can read.

## Textures

None are included. The pine and stone pictures below come from [Pine wood](https://github.com/StoryUniverseStudio/wood-pine) and [Weathered stone](https://github.com/StoryUniverseStudio/stone-weathered). The limewash itself uses no images.

They were made by [ambientCG](https://ambientcg.com/) and released under CC0. No credit is required, but they deserve it.

| Used for | Texture | Original | Also listed at | Download used |
|---|---|---|---|---|
| Pine boards | Wood 098 | [ambientCG](https://ambientcg.com/a/Wood098) | [CC0 Textures](https://cc0-textures.com/t/cc0t-wood-098) | [8K JPG](https://ambientcg.com/get?file=Wood098_8K-JPG.zip) |
| Board ends | Tree End 003 | [ambientCG](https://ambientcg.com/a/TreeEnd003) | [CC0 Textures](https://cc0-textures.com/t/cc0t-tree-end-003) | [4K JPG](https://ambientcg.com/get?file=TreeEnd003_4K-JPG.zip) |
| Stone under the limewash | Rock 050 | [ambientCG](https://ambientcg.com/a/Rock050) | [CC0 Textures](https://cc0-textures.com/t/cc0t-rock-050) | [8K JPG](https://ambientcg.com/get?file=Rock050_8K-JPG.zip) |

See [ambientCG's licence page](https://docs.ambientcg.com/license/) for their terms.

## Made with AI assistance

This was made with AI assistance, using **Claude Opus 5.6** by [Anthropic](https://www.anthropic.com/) (model ID `claude-opus-5-6`) in [Claude Code](https://claude.com/claude-code).

- **What the AI did:** wrote the Blender Python scripts that generate the models and materials, rendered the previews and wrote this readme.
- **What a person did:** directed the work, set the quality target and reviewed the results.
- **What isn't from this process:** the texture images, which are ambientCG's work, as credited above.

## Licence

[CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/). You can copy, change and use this for anything, including commercial work, without asking or giving credit. The full text is in [LICENSE](LICENSE).

## Versions

- **1.0.2:** now lists Weathered stone 1.0.2 and Pine wood 1.0.3. The Blender files are the same
- **1.0.1:** the script has moved to [Asset authoring](https://github.com/StoryUniverseStudio/asset-authoring). The materials are the same
- **1.0.0:** first version
