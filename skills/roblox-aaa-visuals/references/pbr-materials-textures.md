# Roblox PBR Materials & Textures Mastery (AAA Reference)

Deep technical guide to Roblox's PBR pipeline (`SurfaceAppearance`, `MaterialVariant`), texture authoring, wet/reflective floor techniques, trim sheets, and Blender baking.

## 1. Engine Precedence & Class Selection

Understand exactly which material layer wins in Roblox's renderer (common source of "why didn't my texture/reflection change?" bugs):

1. **`SurfaceAppearance` (child of `MeshPart`) - HIGHEST PRECEDENCE**
   - Full per-asset PBR: `ColorMap`, `NormalMap`, `RoughnessMap`, `MetalnessMap`, plus `EmissiveMaskContent`, `EmissiveStrength`, `EmissiveTint`, and `AlphaMode` (`Overlay`, `Transparency`, `TintMask`).
   - **Overrides and ignores** `MaterialVariant` and `BasePart.Reflectance` completely.
   - Use for: hero architectural kits, carved columns, furniture, sculpted props, trim-sheeted modular meshes, and assets needing baked ambient occlusion or emissive masks.
2. **`MaterialVariant` (child of `MaterialService`, referenced by `BasePart.MaterialVariant` or `SetBaseMaterialOverride`)**
   - Full tileable PBR (`ColorMap`, `NormalMap`, `RoughnessMap`, `MetalnessMap`, `StudsPerTile`, `MaterialPattern`).
   - **Ignores** `BasePart.Reflectance`, and is ignored by any `MeshPart` with a `SurfaceAppearance`.
   - Preserves `BaseMaterial` footstep acoustics and physics properties! Always pick the matching `BaseMaterial` (e.g., `WoodPlanks`, `Slate`, `Concrete`, `Metal`).
   - Use for: walls, floors, ceilings, walkways, cliffs, and Terrain overrides.
3. **Native `BasePart.Material` + `BasePart.Reflectance` - LOWEST PRECEDENCE**
   - `Reflectance` (`0` to `1`) only works on non-PBR `SmoothPlastic`, `Plastic`, and `Glass` (when no `SurfaceAppearance` or `MaterialVariant` overrides them). It blends the `Sky` cubemap modulated by `EnvironmentSpecularScale`.

## 2. The 5 PBR Maps - Strict Technical Specifications

All maps in a `SurfaceAppearance` or `MaterialVariant` **must share the same aspect ratio** (and ideally identical resolution, e.g. `1024x1024` for world surfaces, `512x512` for small props).

### A. `ColorMap` (Albedo - sRGB)
- **Physical value range**: Never paint pure black (`0,0,0`) or pure white (`255,255,255`).
  - Darkest charcoal/iron/basalt: sRGB `30` to `55`.
  - Brightest clean snow/plaster/white marble: sRGB `215` to `238`.
  - Values outside this range break tone mapping, crush shadows, or blow out under `Future` lighting.
- **No baked directional lighting** in tileable textures! Bake only subtle micro **Ambient Occlusion (AO)** into crevices/grout/bevel joints (10% to 25% darkening) so geometry looks grounded without fighting dynamic shadows.
- **Tintable design**: For `MaterialVariant` reused across multiple color schemes (or `SurfaceAppearance` with `AlphaMode = TintMask` or `Color` tint), author the `ColorMap` neutral/high-value desaturated grayscale (`L ~ 180` to `220`) so multiplying by `BasePart.Color` / `SurfaceAppearance.Color` stays predictable without muddying hue.

### B. `NormalMap` (Tangent Space - OpenGL Y-Up ONLY)
- **CRITICAL**: Roblox uses **OpenGL convention (`+Y` / Green channel pointing UP)**.
- DirectX normal maps (`-Y`, default in some Substance/Quixel exports) render every brick, groove, and dent **inverted** (recessed lines pop out like ridges). Always verify and invert the Green channel (`G = 255 - G`) if sourced from a DirectX pipeline.
- Neutral flat normal is RGB `(128, 128, 255)`.
- Export all `MeshPart` FBX/GLB files with **tangent space / smooth normals** intact; missing tangents silently disable normal mapping.

### C. `RoughnessMap` (Grayscale Linear - THE #1 Realism Driver)
- `0` (pure black) = mirror smooth; `255` (pure white) = chalky matte.
- **Roughness variation sells AAA realism more than polygon count.** Never ship a uniform flat roughness value!
- Calibrated real-world targets for Roblox `Future` lighting:
  | Material | Base Roughness | Variation / Detail |
  |---|---|---|
  | Wet puddles / mirror water film | `0.04` to `0.12` | Sharp puddle mask boundary vs damp concrete (`0.30` to `0.55`) |
  | Polished marble / lacquered wood / glossy tile | `0.12` to `0.24` | Grout/seams at `0.65` to `0.85`, subtle scuff variation `±0.08` |
  | Waxed parquet / varnished oak | `0.20` to `0.34` | Board seams at `0.75`, grain streaks varying `0.16` to `0.42` |
  | Brushed steel / painted industrial metal | `0.24` to `0.42` | Scratches/edges lower (`0.15`), grime/corners higher (`0.65`) |
  | Damp stone / satin ashlar | `0.38` to `0.58` | Mortar joints matte (`0.85`), worn edges smoother (`0.28`) |
  | Dry concrete / sandstone / dry brick | `0.68` to `0.88` | Micro-pitting and subtle oil/wear patches down to `0.48` |
  | Cloth / matte plaster / dry sand | `0.82` to `0.96` | Soft micro-variation only |

### D. `MetalnessMap` (Grayscale Linear - Binary Physics)
- Real materials are either **conductors (metal = `255`)** or **dielectrics (non-metal = `0`)**.
- Avoid mid-gray (`80` to `180`) except on thin transition masks (rust/dust/paint over bare metal).
- Common bug: forgetting to set `Metalness = 1.0` on forged iron bands, brass trims, steel trusses, or door hardware in Blender bakes - leaving them looking like grey plastic even with a metallic color map!
- Metals derive almost all their visual brightness from **specular reflection**, NOT diffuse color. Always ensure `Lighting.EnvironmentSpecularScale >= 0.65` and a rich skybox/local-light environment whenever metals are prominent.

### E. `EmissiveMaskContent` + `EmissiveStrength` + `EmissiveTint` (2025/2026 Roblox PBR)
- Allows selective self-illumination on `MeshPart` `SurfaceAppearance` without splitting off separate `Neon` parts!
- Black (`0`) = no emission; White (`255`) = full emission multiplied by `ColorMap` and `EmissiveTint` and scaled by `EmissiveStrength`.
- Ideal for: glowing lava veins in dark basalt, backlit control panels, window panes, neon trim strips on industrial girders, and magical runes.
- Keep `EmissiveStrength` calibrated so it triggers subtle `Bloom` without clipping large areas into flat white.

## 3. Achieving Wet & Glossy Floor Reflections in Roblox

Because Roblox has no SSR or planar floor mirror reflections on Parts, build the wet/glossy illusion with 4 combined levers:

1. **Puddle-Masked `RoughnessMap`**: Paint organic puddles at `0.06` to `0.15` surrounded by damp material at `0.32` to `0.55`. Keep mortar/expansion joints rough (`0.80`) so reflections break across tiles like real wet floors.
2. **Darker Floor Albedo**: Wet surfaces absorb more diffuse light (darkening ~20% to 35% compared to dry stone/concrete/wood). Lowering diffuse albedo dramatically increases the contrast ratio of specular highlights!
3. **`EnvironmentSpecularScale = 0.85` to `1.0`**: Maximizes cubemap/probe reflections across the wet film.
4. **Sightline-Aligned Local Lights**: Under `Future` lighting, `PointLight`, `SpotLight`, and `SurfaceLight` produce crisp GGX specular streaks across low-roughness floors directly between the light source and the player's camera. Place warm/cool accent lights along walls, pillars, and ceilings so their specular ribbons rake across the floor!
5. **Sky-Tint Compensation Trap**: Under a bright blue sky, a glossy floor (`Reflectance > 0.35` or low roughness + high `EnvironmentSpecularScale`) reflects sky blue and shifts its perceived hue ~40 to 50 degrees toward blue. Fix this by balancing roughness/reflectance and subtle warm floor albedo - NEVER by over-saturating the base color into unnatural neon orange/pink.

## 4. Killing Tiling Repetition & Mastering Texel Density

- **`MaterialPattern = Enum.MaterialPattern.Organic`**: Enable on `MaterialVariant` for rock, cliffs, dirt, sand, asphalt, and large concrete pours. Roblox rotates and blends hex/Voronoi patches to erase grid repetition. Keep `Regular` for bricks, wood planks, floor tiles, and diamond plate!
- **`StudsPerTile`**: Match real-world scale (~3 studs = 1 meter):
  - Bricks / ashlar stone: `6` to `10` studs per tile.
  - Wood planks: `8` to `12` studs per tile.
  - Concrete panels / industrial metal: `10` to `16` studs per tile.
  - Cliff / macro rock: `16` to `28` studs per tile.
- **Trim Sheets (Pro Studio Technique)**: Pack 6 to 10 horizontal architectural strips (baseboard, stone molding, metal girder, rivets, bevel trim, grate, wood beam) into ONE `1024x1024` PBR texture set and UV-map modular Blender meshes onto those strips. Cuts VRAM and draw calls by 5x to 10x while keeping crisp unified texel density!
- **Unified Texel Density**: Keep adjacent surfaces within ~1.5x texel density of each other. Never put a hyper-sharp `1024px` prop next to a stretched `40-stud` blurry wall texture.
- **Z-Fighting Prevention**: When placing puddles, grime decals, or trim plates over floors/walls, offset by at least `0.02` to `0.05` studs (at distance, `0.001` studs still Z-fights due to depth-buffer precision).

## 5. Blender-to-Roblox Baking Checklist

- Model real bevels (`0.02` to `0.05` stud chamfer) on every readable edge >30 degrees; bake normal/roughness edge wear from bevel + curvature nodes.
- Pack AO subtly (15% to 25% multiply) into `ColorMap`, bake `Normal` in **OpenGL (+Y)**, bake `Roughness` (non-color) and `Metallic` (non-color) at `1024x1024` (draft iterations at `512x512`).
- Keep per-mesh triangle budget `<= 10,000` triangles; split multi-material hero assets into aligned child meshes sharing one pivot so each material gets full PBR `SurfaceAppearance`.
- Check all textures against project color rules (e.g. zero prohibited hues, no accidental baked red-brown "blood" stains on stone/wood).
