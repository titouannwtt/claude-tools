# Roblox Volumetrics, Atmosphere & Sky Mastery (AAA Reference)

Technical guide to custom 6-face skyboxes, atmospheric perspective, fake volumetric light shafts (godrays), drifting light particles, and seamless horizons.

## 1. Custom 6-Face `Sky` Cubemaps

The `Sky` object does two critical jobs in Roblox: it draws the background sky AND it serves as the **primary IBL reflection cubemap** for all outdoor specular/metallic/wet surfaces!

- **Never reuse a mismatched skybox**: A generic grey indoor sky or default `sky512` flattens every metallic and glossy reflection on the map.
- **Sun Halo Alignment (Hard Rule: <= 5 degrees)**:
  - Compute the exact sun azimuth and elevation from `Lighting.ClockTime` and `Lighting.GeographicLatitude`.
  - Paint or render the 6-face cubemap (e.g., Cycles equirectangular-to-cubemap) with the bright sun glow matching that exact vector, or align via `Sky.SkyboxOrientation`.
  - If the painted sun halo sits opposite the actual directional shadow vector, players immediately feel visual dissonance.
- **Contrast Drives Specular Sparkle**: A skybox with crisp cumulus clouds, deep zenith blue, and a bright warm horizon produces dramatically richer reflections on metal, glass, water, and glossy floors than a flat pastel gradient.
- **Lower Hemisphere (Bottom Face)**: Never leave the bottom skybox face pitch-black (`0,0,0`)! Paint it to approximate the map's ground/sea/lava average tone so downward-facing metal and curved surfaces bounce realistic color instead of turning dead black.
- **Horizon Seam Continuity**: Match the `Sky` horizon band color within ~20 RGB units of distant horizon impostor rings or terrain water so no sharp band or flat void strip appears at the horizon line.

## 2. `Atmosphere` - Aerial Perspective & Depth

`Atmosphere` (child of `Lighting`) simulates Mie and Rayleigh scattering over distance:

- **`Density`**:
  - Clear bright outdoor arena: `0.22` to `0.34`.
  - Atmospheric hall / cavern / golden hour: `0.30` to `0.42`.
  - Heavy mist / abyssal shaft: `0.42` to `0.55` (never so thick that gameplay threats lose silhouette contrast).
- **`Offset`**: `0.0` to `0.35` (pushes the start of visible haze further back so foreground players and props stay razor-sharp).
- **`Color`**: Primary air tint. Match to sky/key light temperature (soft sky-cyan for sunlit arenas, warm honey-gold for western/desert halls, cool slate-blue for nocturnal cathedrals).
  - **Khaki/Olive Trap**: Avoid hues between 50 and 90 degrees at saturation > 0.10; they make air look sickly greenish-yellow.
- **`Decay`**: Distant color absorption (darker/cooler shift for distance separation - e.g., deep indigo-blue for outdoor sky decay, warm burnt-amber for volcanic/lava caverns).
- **`Glare` (`0.0` to `1.0`) & `Haze` (`0.0` to `3.5`)**:
  - `Glare` creates a soft atmospheric bloom around the sun direction (`0.2` to `0.5` for golden hour/skylight arenas; `0` when sun is hidden).
  - `Haze` blends the distant horizon smoothly into `Atmosphere.Color` (`1.0` to `2.5` for outdoor vistas; `0.5` to `1.5` for large halls >30m).
- **Avoid stacking `Clouds` on painted clouds**: If the custom 6-face `Sky` already has rich painted cumulus clouds, omit Roblox's `Clouds` object or keep `Cover` minimal so two conflicting cloud layers do not fight.

## 3. Volumetric Godrays & Light Shafts (Pro `Beam` Technique)

Roblox has no native volumetric light-shaft raymarching for windows, skylights, stained glass, or lava vents. Pro showcases build unmistakable AAA godrays using layered **`Beam`** ribbons + subtle dust particles:

### Exact `Beam` Godray Recipe
1. **Anchor Pair**: Place `Attachment0` at the light opening (window frame, stained-glass arch, skylight mullion, or lava vent) and `Attachment1` along the **exact light direction vector** (within 5 degrees of sun vector for sunlit windows, or angled inward/upward for lava pits) terminating just past the floor/wall impact zone.
2. **Texture**: Use a soft vertical/radial fade gradient PNG (soft feathered edges on left/right so the beam NEVER shows hard rectangular edges; smooth bright core near `Attachment0` tapering softly to zero at `Attachment1`).
3. **Key Properties**:
   - `FaceCamera = true` (eliminates paper-thin edge-on disappearance).
   - `LightEmission = 0.75` to `1.0` (additive atmospheric glow that blends cleanly over dark backgrounds without darkening them).
   - `LightInfluence = 0.0` to `0.15` (so the shaft glows consistently regardless of shadow boundaries).
   - `Width0` = opening width (`4` to `14` studs); `Width1` = `Width0 * 1.35` to `1.8` (gentle natural cone expansion).
   - `Transparency`: `NumberSequence` starting at `1.0` (t=0, prevents hard cut at window frame) -> peak `0.78` to `0.88` (t=0.12 to 0.35) -> soft fade `0.94` (t=0.75) -> `1.0` (t=1.0, zero floor clipping seam!).
   - `Color`: Match the light source (golden sun `255, 224, 160`, stained-glass moonlight `130, 175, 255`, molten lava glow `255, 165, 65`).
   - `TextureSpeed = 0.02` to `0.06` (ultra-slow upward or diagonal drift for subtle living air motion).
   - `Segments = 1` (straight light shaft = minimal geometry cost).
4. **Layering**: Stack 2 to 3 slightly offset/overlapping beams per major window bay or skylight with slightly different widths and opacities (`0.84` and `0.90`) for convincing volumetric depth without heavy overdraw.
5. **Camera Proximity Fade (Client Script)**:
   - On the client, softly interpolate beam transparency toward `1.0` when the camera gets closer than `12` to `18` studs so players walking through a sunbeam never see a flat billboard snap.
   - Disable or thin godray beams on low graphics quality (`QualityLevel <= 3`) to protect mobile fill rate.

### Pairing with Dust Motes / Atmospheric Haze (`ParticleEmitter`)
- Place a wide, low-rate `ParticleEmitter` inside the illuminated volume:
  - Soft circular bokeh dot texture, tiny size (`0.08` to `0.22` studs), very slow drift (`Speed = 0.2` to `0.8`), `LightEmission = 0.8`, `Transparency` fade in/out (`1 -> 0.55 -> 1`), low `Rate` (`3` to `8` particles/sec per zone).
  - Instantly brings static interiors (cathedrals, saloons, industrial pits, skylights) to life!

## 4. Horizon & Sky Continuity

- **Never expose the edge of the world**: Beyond the playable arena, wrap 2 to 3 silhouette depth layers (midground architectural fringe -> distant mountain/city/sea impostor ring -> custom `Sky` cubemap).
- **Client-side horizon rings**: Spawn heavy distant horizon rings on the client per active arena (with `ModelStreamingMode.Persistent` under `StreamingEnabled`) so distant silhouettes never pop out or bloat server memory.
- **Unlit painted panoramas**: Any painted distant backdrop card must have `CastShadow = false` and balanced luminance matching `Atmosphere` haze so it never casts fake shadows onto the world or turns into a black slab.
