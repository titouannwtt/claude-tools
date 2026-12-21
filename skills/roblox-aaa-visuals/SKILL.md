---
name: roblox-aaa-visuals
description: Master technical and artistic reference for AAA Roblox visuals - PBR textures and materials (SurfaceAppearance, MaterialVariant, EmissiveMaskContent, TintMask, OpenGL normals, roughness, wet reflections, trim sheets), Realistic/Future lighting (IBL, exposure, bounce-light fakes, warm/cool contrast, shadows, post-processing), atmosphere, custom skyboxes, volumetric godrays (Beams and particles), AAA non-swimming water and lava stacks, structural architectural coherence, and performance scaling. Use EVERY time a Roblox map, arena, room, lobby, set, water/lava hazard, material set, or lighting profile is created, redesigned, upgraded, or audited, even when the request does not name this skill. French triggers - "textures Roblox", "eclairage Roblox", "lumiere Roblox", "map AAA", "creer une map", "ameliorer la map", "eau AAA", "lave AAA", "reflets", "volumetrique", "coherence architecturale", "PBR Roblox".
---

# roblox-aaa-visuals

Authoritative engineering and art-direction skill for pushing Roblox Studio visuals to AAA studio quality while respecting real engine constraints and 60 FPS budgets.

## How to Apply

1. **Respect the project's own norm first.** If the game repository defines stricter rules (e.g., content safety/color bans, frozen gameplay hitboxes, linked maps, asset upload gates), those rules win over any generic default here.
2. **Load only the reference guides you need** before designing, coding, or auditing:
   - `references/lighting-mastery.md` : Unified Realistic/Future lighting, IBL, bounce-light fakes, warm/cool hierarchy, exposure, post-processing, indoor sealing, and 120-stud light overlap budgets.
   - `references/pbr-materials-textures.md` : `SurfaceAppearance` vs `MaterialVariant`, `EmissiveMaskContent`, `TintMask`, OpenGL Y-up normals, physical albedo bounds, wet/reflective floor tricks, `MaterialPattern.Organic`, trim sheets, texel density, and Blender baking.
   - `references/volumetrics-atmosphere-sky.md` : 6-face custom `Sky` cubemaps, sun-halo alignment, `Atmosphere` tuning, volumetric godray `Beam` stacks with proximity fade, dust motes, and horizon continuity.
   - `references/water-and-lava-aaa.md` : Terrain Water vs 6-layer AAA non-swimming Water and Lava/Magma stacks (subsurface glow, dual counter-scrolling caustics/veins, Gerstner ripples, floating basalt crust plates, upward bounce lighting, flipbook embers/steam).
   - `references/architecture-coherence-composition.md` : Structural load-path credibility (columns matching vaults/roofs, support brackets, base/capital/cornice transitions), Roblox scale (3 studs/m, 5.5-stud avatar), macro/meso/micro density homogeneity, composition, and mobile scaling.
3. **Run the deterministic audit script** on any lighting or PBR config JSON before shipping:
   ```bash
   python3 ~/.claude/skills/roblox-aaa-visuals/scripts/audit_visual_config.py doctor
   python3 ~/.claude/skills/roblox-aaa-visuals/scripts/audit_visual_config.py audit-lighting <profile.json>
   python3 ~/.claude/skills/roblox-aaa-visuals/scripts/audit_visual_config.py audit-pbr <materials.json>
   python3 ~/.claude/skills/roblox-aaa-visuals/scripts/audit_visual_config.py checklist --category all
   ```
4. **Never fake visual QA.** Automated config audits catch physics and math mistakes early, but final sign-off requires real Studio captures at target quality (`QualityLevel.Level21` on desktop plus mobile tier check) inspected for crushed blacks, blown highlights, reflections, and architectural credibility.

## Roblox Engine Truths (Capabilities vs Hard Limits)

Know what Roblox can genuinely achieve versus what must be engineered with clever workarounds:

| Visual Goal | Native Roblox Capability | Hard Engine Limit | AAA Workaround |
|---|---|---|---|
| Sharp local shadows & speculars | `LightingStyle = Realistic` (`Future`), local `PointLight`/`SpotLight`/`SurfaceLight` up to 120 studs | High cost when multiple shadow-casting lights overlap in the voxel grid | Use `Shadows = true` only on hero key lights; keep ranges tight; disable `CastShadow` on small props |
| Glossy / wet floor reflections | GGX specular lobes from local lights + `Sky` cubemap + Indoor Dynamic Environment Maps | **No SSR, no planar mirror reflections, no real-time raytracing** on `BasePart`/`MeshPart` | Low-roughness puddle maps (`0.06` to `0.20`), `EnvironmentSpecularScale = 0.85` to `1.0`, darker floor albedo for specular contrast, local lights aligned with sightlines |
| Indirect bounce illumination | `EnvironmentDiffuseScale` + Indoor Dynamic Environment Maps | **No real-time global illumination (GI) bounce**; shadowed pockets crush to black | Sealed indoor shells + unshadowed low-brightness (`0.2` to `0.8`) bounce `PointLight`/`SurfaceLight` tinted to the floor/wall/liquid color |
| Volumetric light shafts / godrays | `SunRaysEffect` (screen-space, sun only) + `Atmosphere` | **No native volumetric raymarching** for windows, lamps, or spotlights | Angled `Beam` ribbons with soft vertical gradient, `FaceCamera = true`, `LightEmission = 0.6` to `1.0`, distance fade, paired with faint drifting dust `ParticleEmitter` |
| Glowing fissures / windows / trims | `SurfaceAppearance.EmissiveMaskContent`, `EmissiveStrength`, `EmissiveTint` + `BloomEffect` | `Neon` parts blow out to flat white if too bright or large | Use `EmissiveMaskContent` on meshes or muted emissive colors under `Bloom.Threshold >= 1.2` |
| Swimmable vs Hazard Water / Lava | `Terrain` Water has real depth refraction and reflections | `Terrain` Water forces swimming physics (breaks death pits and platformers) | Build the 6-layer non-swimming stack (`references/water-and-lava-aaa.md`): subsurface bed + counter-scrolling caustics/veins + specular top + floating crusts + upward bounce lights + particles |

## Master 5-Step AAA Pipeline

Execute in this order so each layer reinforces the next instead of compensating for broken foundations:

1. **Structural Coherence First (`architecture-coherence-composition.md`)**
   - Verify load paths before lighting or texturing: massive stone pillars must support proportional stone arches/rib vaults (never a thin wooden shed roof); overhangs need corbels/brackets; pipes and cables must terminate cleanly into walls or housings; no unsealed black voids behind windows or roofs (breaks Indoor Dynamic Environment Maps).
   - Check macro/meso/micro detail density: never place a high-detail mesh next to an untextured flat block.
   - Smooth curved geometry only: never approximate arches, vaults, domes, or pipes with tilted rectangles or low-segment polygons (`>= 20` to `24` radial/curve segments in Blender, dense Bezier/curved staves in Luau).
   - Parsimonious grounded catalog dressing: exploit existing catalog assets for logical wall/alcove micro-details and optional cover/climb props, and strictly avoid random or floating streetlamps. Target the weakest non-AAA elements surgically first (bare cover blocks, raw balcony undersides, primitive benches/counters/cranes/luminaires, floating wall plaques) instead of vague global tweaks.
   - Visual stairs over smooth slope hitboxes: on fast arcade arenas where smooth ramp movement is required, keep the existing smooth invisible ramp hitbox unchanged and place real non-collidable (`CanCollide = false`) architectural stair treads + stringers aligned within `<= 0.2 stud` of the slope pitch line.
2. **PBR Material & Texture Foundation (`pbr-materials-textures.md`)**
   - Calibrate albedo in physical range (sRGB 30 to 235; never pure 0 or 255). Darken wet/polished floors slightly so specular highlights pop.
   - Verify OpenGL Y-up normal maps (`Normal_GL`), binary dielectric/metal `MetalnessMap`, and intentionally varied `RoughnessMap` (roughness contrast sells realism faster than polygon count).
   - Remember precedence: `SurfaceAppearance` overrides `MaterialVariant` and `BasePart.Reflectance`. `MaterialVariant` overrides `BasePart.Reflectance`.
   - Native geometry for PBR: always use native `WedgePart` or `MeshPart` (never `Part + SpecialMesh(Wedge)`, which strips `MaterialVariant`), ensure `part.Material == MaterialVariant.BaseMaterial`, and avoid built-in Roblox `Slate` under local `PointLight`s (bumpy specular foil look; use matte `Concrete` + custom `MaterialVariant`).
   - Use `MaterialPattern.Organic` on large natural surfaces (rock, dirt, sand, concrete) and trim sheets on modular architecture.
3. **Lighting & Bounce Hierarchy (`lighting-mastery.md`)**
   - Set `LightingStyle = Realistic` (`Future`), `GlobalShadows = true`, `ShadowSoftness = 0.12` to `0.22`.
   - Cap `Ambient` (`<= 110` outdoor day, `<= 70` closed indoor without sun). **Never raise `Ambient` to brighten dark rooms** (it destroys depth and washes out contrast).
   - Build a 3-tier hierarchy: Key (sun/moon or hero ceiling fixtures with `Shadows = true`) -> Fill/Bounce (unshadowed soft color-matched `PointLight`/`SurfaceLight` to lift crushed blacks) -> Accent (warm/cool focal highlights).
   - Pair contrasting color temperatures (warm tungsten/amber/magma vs cool sky/moonlight/steel).
4. **Atmosphere, Sky, Volumetrics & Liquids (`volumetrics-atmosphere-sky.md`, `water-and-lava-aaa.md`)**
   - Match custom 6-face `Sky` cubemap sun halo within 5 degrees of `ClockTime`/`GeographicLatitude`.
   - Tune `Atmosphere` (`Density <= 0.40` for clear readability, zero khaki/olive tint).
   - Add directional `Beam` godrays from skylights/windows/pits (`Beam.Segments >= 10`, NEVER `1` with zero-alpha endpoints which renders invisible; set local `Attachment.Position` offsets rather than `WorldPosition` before `Parent`; in `@lune/roblox`, always write `att.CFrame = roblox.CFrame.new(...)` because `att.Position` does not serialize `CFrame` in `.rbxm`) and upgrade any water or lava pit with the full 6-layer depth + caustic/vein + upward bounce + particle recipe.
5. **Post-Processing & Performance Scaling**
   - Subtle polish only: `ColorCorrection` (`Contrast 0.05` to `0.20`, `Saturation -0.05` to `0.20`), `Bloom` (`Threshold 1.1` to `2.2`, `Intensity 0.15` to `0.40`), `ExposureCompensation` (`-0.4` to `+0.6`). Keep `DepthOfField` off during active gameplay.
   - Cap textures at 1024 px for world surfaces (512 px for minor props), set `CastShadow = false` on non-structural high vaults, fine trim moldings, and corridor ceilings (-70% to -80% shadow triangles), gate heavy particles/beams/grass on low graphics quality, and avoid overlapping high-range shadow lights.

## Quick Anti-Pattern Checklist (Instant Rejects)

- Raising `Ambient` above 110 (day) or 70 (closed interior) instead of adding bounce fill lights.
- Setting `EnvironmentSpecularScale` near 0 on scenes with metal, polished wood, or wet floors.
- Leaving `RoughnessMap` flat gray (`0.5` to `0.8`) everywhere so wood, stone, wet concrete, and metal read identically like chalk.
- Exporting DirectX (Y-down) normal maps into Roblox (causes inverted bumps/cracks).
- Using `Glass` material over translucent water, particles, or decals (Roblox `Glass` hides translucent objects behind it).
- Leaving gaps in indoor ceilings/walls (causes outdoor sky reflections to bleed inside under `Future` lighting).
- Disproportionate architecture (huge stone columns holding up a flimsy wood truss roof, floating props, bare 90-degree box edges with zero trim).
- Gluing cylindrical "boudin" (sausage-tube) `PartType.Cylinder` primitives along wall tops, ledges, curbs, parapets, baseboards, or platform edges to fake bevels or architectural borders (never use round cylinders as wall trim; use clean stepped/chamfered architectural copings, flat/beveled trim profiles, or sculpted Blender `MeshPart` moldings, reserving cylinders strictly for genuinely cylindrical elements such as columns, handrails, and industrial pipes).
- Using `Terrain` Water in non-swimmable hazard pits where swimming breaks game rules.

## On Script Error

`audit_visual_config.py` prints JSON to stdout and returns exit code `0` (pass/warnings only), `1` (blocking visual errors found), or `2` (invalid arguments/file). Fix every blocking finding before capturing in Studio.
