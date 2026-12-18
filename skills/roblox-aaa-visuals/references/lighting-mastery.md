# Roblox Lighting Mastery (AAA Reference)

Comprehensive technical guide for configuring Roblox's Unified Lighting (`Realistic` / `Future`), image-based lighting (IBL), shadows, bounce-light fakes, color temperature, and post-processing.

## 1. Engine Foundation

Configure these in the place file (`.rbxl` / Rojo project properties), not repeatedly at runtime:

- **`LightingStyle` / `Technology`**: Always use `Realistic` (`Enum.Technology.Future`) for AAA fidelity. Enables per-pixel GGX specular lobes, sharp local-light shadows (`PointLight`, `SpotLight`, `SurfaceLight`), and Indoor Dynamic Environment Maps.
- **`PrioritizeLightingQuality = true`**: Keeps high-fidelity lighting and local shadows intact at close/mid range on lower-tier devices by scaling draw distance first instead of falling back to blurry voxel lighting.
- **`GlobalShadows = true`**: Mandatory for grounding geometry (exception: enclosed vertical tubes/tunnels where global sun shadows create pitch-black artifacts).
- **Local Light Range (120-stud cap)**: Modern Roblox caps `PointLight`, `SpotLight`, and `SurfaceLight` range at 120 studs. Never default to huge ranges: overlapping local lights scale exponentially in the voxel/cluster grid and crush mobile FPS.

## 2. Global Lighting Calibration

### Ambient & OutdoorAmbient (The #1 Mistake in Roblox)
- `Ambient` adds flat unshaded light to every shadowed pixel. High `Ambient` makes maps look like 2014 flat plastic.
- **Hard ceilings**:
  - Outdoor daylight: every RGB channel `<= 110` (sweet spot: cool shadow blue-slate like `65, 78, 98`).
  - Interior with >10 local lights: every channel `<= 130` (prefer `55` to `85`).
  - Enclosed interior without sun (`Brightness = 0` or solid roof): mean channel `<= 70` (`35` to `65`).
  - Night exterior: every channel `<= 90` (deep cool indigo/slate).
- **Rule**: To brighten a dark interior or eliminate crushed blacks (`> 3%` of pixels below 5% luminance), NEVER raise `Ambient`. Add unshadowed bounce fill lights or raise `EnvironmentDiffuseScale` / `ExposureCompensation`.

### Image-Based Lighting (IBL)
- **`EnvironmentDiffuseScale` (`0.75` to `1.0` day; `0.4` to `0.85` interior)**: Controls indirect sky/probe diffuse light. Gives natural soft color wrap around curved meshes and crevices without flattening contrast like `Ambient`.
- **`EnvironmentSpecularScale` (`0.75` to `1.0` default)**: Drives glossy, metallic, polished wood, and wet-floor reflections from the `Sky` cubemap and Indoor Dynamic Environment Maps.
  - *Exception*: Scenes dominated by raw low-roughness bare `Metal`/`DiamondPlate` under bright skies may clip to white at `1.0`; dial back to `0.35` to `0.65` or raise metal roughness slightly.
- **Indoor Dynamic Environment Maps (Sealing Requirement)**:
  - Roblox automatically generates indoor reflection probes only when a room is **geometrically sealed** (solid roof, walls, floor).
  - Gaps between ceiling trusses and outer walls leak bright outdoor sky probes into dark interiors, causing floors and pillars to reflect bright blue sky unrealistically. Always close ceiling/clerestory shells with opaque backing or tinted stained-glass/window housings.

### Sun Angle, Brightness, Exposure & ColorShift
- **Sun Angle**: Avoid noon overhead (`ClockTime = 12`). Use `8.5` to `10.5` or `14.5` to `16.5` (`GeographicLatitude` 25 to 45) so sunlight rakes diagonally across architecture, carving shadows and normal-map relief across floors and facades.
- **`Brightness`**: Keep baseline between `1.8` and `3.0` for outdoor sun; `0` for fully underground/sealed interiors (so sun does not leak through thin seams).
- **`ExposureCompensation`**: Camera aperture trim, keep in `-0.4` to `+0.6`. Use it for final exposure centering after lights and albedos are calibrated.
- **`ShadowSoftness`**: `0.10` to `0.22` for crisp sunlit architecture; `0.25` to `0.40` for overcast/soft moods. Above `0.50` detaches objects from the ground.
- **`ColorShift_Top` & `ColorShift_Bottom`**:
  - Outdoor: cool `Ambient` + warm `ColorShift_Top` (e.g., golden afternoon `255, 224, 185`, with `R - B >= 20` after 16:00).
  - Beware green/foliage maps: pushing strong yellow-orange `ColorShift_Top` onto green surfaces turns them muddy khaki/olive. Keep shift moderate or compensate albedo hue.

## 3. Lighting Hierarchy & Faking Global Illumination Bounce

AAA maps never rely on a single global light. Build a deliberate 3-tier hierarchy:

1. **Key Light (Primary directional energy)**
   - Outdoor: Sun (`GlobalShadows = true`).
   - Indoor: Hero overhead chandeliers, skylight `SpotLight`/`SurfaceLight`, or furnace/lava pits with `Shadows = true` (at least 1 shadow-casting light per ~150 m2, 25% of local fixtures shadowed).
2. **Bounce / Fill Lights (Faking GI - eliminates crushed blacks)**
   - Place invisible unshadowed (`Shadows = false`) low-brightness (`0.20` to `0.85`) `PointLight` or wide `SurfaceLight` nodes near major bounce surfaces:
     - **Above wooden/warm floors**: warm amber bounce (`255, 200, 145`) pointing up/out to light underside of beams and vaults.
     - **Above water pools**: upward-pointing `SurfaceLight` tinted turquoise-cyan (`70, 205, 240`) illuminating shaft walls from below.
     - **Above lava/magma pits**: upward-pointing `SurfaceLight` + staggered `PointLight` column tinted amber-gold (`255, 155, 45`) casting rising heat glow across rock columns.
     - **Inside window reveals**: inward-pointing `SurfaceLight` matching sky/sun color so daylight visibly enters rooms.
3. **Accent & Rim Lights (Focal guidance & material sparkle)**
   - Warm tungsten sconces/pendants (`2700K` to `3200K`: `255, 196, 128`) contrasted against cool steel/moonlight/cyan accents (`6500K` to `9000K`: `140, 195, 255`).
   - **Rule of tight cones**: Tight range (`8` to `14` studs for wall torches/sconces) creates dramatic pools of light and rich shadows; oversized ranges (`25+` studs) flood rooms into uniform beige mud.
   - **Fixture grounding**: Every visible light source must have a physical luminaire (lamp, torch, panel, skylight, glowing pit) within ~2 studs, and no luminaire should look dead/matte-black while emitting light.

## 4. Value & Exposure Targets (Histogram Discipline)

Measure captures (without HUD) in 0 to 255 luminance:
- **Dynamic range**: 5th percentile (`p5`) `<= 40`, 95th percentile (`p95`) between `150` and `240`, spread `p95 - p5 >= 110`.
- **Blown highlights (`> 95%` luminance)**: `<= 1%` on gameplay views (`<= 2%` on sky/horizon views, excluding sun disc).
- **Crushed blacks (`< 5%` luminance)**: `<= 3%` outside intentional abyss/void pits.
- **Zone separation**: Floor, walls, and ceiling/sky should separate by at least `20` luminance levels so silhouettes read instantly in under 3 seconds.

## 5. Post-Processing Stack (Subtle Finish, Never a Crutch)

Place inside `Lighting`:
- **`ColorCorrectionEffect`**:
  - `Contrast`: `0.05` to `0.20` (adds crisp depth without crushing blacks).
  - `Saturation`: `-0.05` to `+0.20` (slightly positive `0.08` to `0.18` for vibrant/joyful games; never crank above `0.25`).
  - `Brightness`: `-0.05` to `+0.05` (leave near `0`; use `ExposureCompensation` instead).
  - `TintColor`: Very subtle grade (e.g., `255, 248, 238` warm tungsten or `242, 248, 255` crisp daylight). Heavy tints destroy material fidelity.
- **`BloomEffect`**:
  - `Threshold`: `1.2` to `2.2` (so only true emissives, windows, and hot specular highlights bloom - never normal diffuse walls!).
  - `Intensity`: `0.15` to `0.40`.
  - `Size`: `18` to `28`.
- **`SunRaysEffect`** (outdoor / skylight scenes only):
  - `Intensity`: `0.02` to `0.08`, `Spread`: `0.10` to `0.35`. Remove if sun is hidden (zero wasted shader cost).
- **`DepthOfFieldEffect`**:
  - **OFF during gameplay** (blurs distant threats and washes out panoramas). Enable only for fixed menu dioramas or cinematic close-ups.

## 6. Performance Guardrails for Future Lighting

- Set `CastShadow = false` on small clutter, wires, foliage cards, floor decals, and transparent overlays.
- Keep `Range` tightly tailored to the fixture's real visual reach; avoid overlapping more than 3 to 4 shadow-casting local lights on the same floor tile.
- Prefer `SpotLight` (directional cone) or `SurfaceLight` (hemisphere) over omnidirectional `PointLight` whenever light only needs to go one way (overhead pendants, wall sconces, upward pit glow): `SpotLight`/`SurfaceLight` wastes fewer shadow-map texels and produces cleaner architectural pools.
