# Roblox AAA Water & Lava Mastery (Reference)

Deep engineering and visual art guide to achieving AAA water and lava/magma in Roblox Studio - covering BOTH `Terrain` Water (swimmable zones) AND the **6-Layer Non-Swimming AAA Stack** required for hazard pits, platformers, cisterns, and volcanic craters where `Terrain` Water would break gameplay rules by making characters swim.

## 1. Critical Engine Decision: Terrain Water vs Custom Non-Swimming Stack

| Criterion | Roblox `Terrain` Water (`WriteVoxelChannels`) | 6-Layer Custom Non-Swimming Stack (Parts / MeshParts / Textures / Lights) |
|---|---|---|
| **Player enters & swims?** | YES (native buoyancy & swimming state) | NO (player falls cleanly through to death plane; zero swim hijack) |
| **Real depth refraction / SSR?** | YES (native screen-space depth refraction & reflections) | Faked via stacked translucent caustic/specular layers + subsurface glow |
| **Lava / glowing magma?** | NO (Terrain Water cannot glow or support floating solid basalt crusts) | YES (full emissive core + animated fissures + floating crust plates + upward glow) |
| **Client-per-arena isolation?** | Global per client (`Terrain.WaterColor`, `WaterWaveSize` affect whole place) | 100% localized per arena / pit (multiple arenas can have different liquids simultaneously!) |
| **Best use case** | Decorative oceans beyond reach, swimmable lagoons, lobby shores | Death pits, flooded shafts, industrial cisterns, volcanic lava craters, syrup corridors |

### Terrain Water Tuning (When Swimmable / Decorative Horizon)
- Keep `WaterWaveSize` subtle (`0.05` to `0.15`) and `WaterWaveSpeed` calm (`6` to `12`) to avoid cartoon wobble and save GPU vertex cost.
- `WaterReflectance`: `0.65` to `0.95` (pairs with custom skybox).
- `WaterTransparency`: `0.25` to `0.50` over a sculpted, painted seabed (sandy shallows transitioning to deep teal-navy floor). Never leave an empty flat grey void beneath transparent water.

---

## 2. The 6-Layer AAA Non-Swimming Water Stack (Cisterns, Flooded Shafts, Pools)

A single flat blue part with a scrolling texture ALWAYS looks cheap and amateur. AAA non-swimming water achieves luminous depth, shimmering caustics, specular sky reflection, and realistic wall bounce by stacking **6 thin, non-colliding, shadow-free layers** (`CanCollide = false`, `CanQuery = false`, `CastShadow = false`):

### Layer 1: Deep Subsurface Bed (`y = waterY - 12` to `-18` studs)
- Dark deep-ocean teal-navy floor (`RGB ~ 8, 42, 68`), `Material = SmoothPlastic`, `Reflectance = 0`.
- Gives real parallax depth when viewed from high above (like looking down a flooded industrial shaft).
- Add submerged architectural hints (dark concrete ribs, pipes, sunken grates, or faint floor tiles at `Transparency = 0`) that become progressively veiled by the mid-water fog layers!

### Layer 2: Luminous Subsurface Scattering Glow (`y = waterY - 4` to `-7` studs)
- Translucent glowing aqua-turquoise plane (`RGB ~ 24, 175, 215`, `Material = Neon` OR muted `SmoothPlastic` + backlit upward `SurfaceLight`s, `Transparency = 0.55` to `0.72`).
- Creates that signature AAA sunlit-pool turquoise glow radiating from inside the water volume (not painted flat on top!).
- Keep `Neon` luminance restrained (or use `Transparency >= 0.60`) so `Bloom` adds a soft aquatic halo without clipping pixels above 95% white.

### Layer 3: Dual Counter-Scrolling Underwater Caustics (`y = waterY - 1.5` and `y = waterY - 0.6`)
- Two overlapping thin sheets (`offset >= 0.4` studs apart to prevent Z-fighting), `Transparency = 1` on the base part, carrying **`Texture`** objects on `Top` face:
  - **Sheet A**: crisp bright cyan-white caustic web texture (`StudsPerTileU/V = 18` to `26`), `Transparency = 0.52` to `0.65`, scrolling diagonally `(+u, +v)` at slow speed (`0.6` to `1.1` studs/s).
  - **Sheet B**: larger secondary caustic/ripple interference texture (`StudsPerTileU/V = 28` to `38`), `Transparency = 0.62` to `0.74`, scrolling counter-diagonally `(-u * 0.7, +v * 0.85)` at a different speed (`0.4` to `0.8` studs/s).
- Counter-directional dual-phase scrolling creates organic, non-repeating interference shimmer identical to real refractive caustics!
- Optional pro upgrade: project a subtle animated caustic `Texture` strip along the **wet lower walls** (`waterY` to `waterY + 12` studs, `Transparency = 0.78` to `0.88`) so light visibly dances up the surrounding concrete/stone shaft!

### Layer 4: Specular Surface Skin (`y = waterY`)
- Thin surface plane (`Material = SmoothPlastic`, `Color = RGB(36, 158, 198)`, `Transparency = 0.28` to `0.42`, `Reflectance = 0.42` to `0.62`).
  - **TRAP**: Do NOT use `Material = Glass` if you want the translucent caustics, subsurface glow, or particles underneath to remain visible - Roblox's `Glass` shader hides translucent objects behind it! Use `SmoothPlastic` + `Reflectance` (modulated by `EnvironmentSpecularScale >= 0.85`), OR a custom low-roughness PBR `MaterialVariant`/`SurfaceAppearance` normal-rippled plane if you do not need transparency!
- **Hero Upgrade (Gerstner Skinned Mesh)**: For large hero surfaces, import a subdivided Blender grid rigged with bones and animate subtle Gerstner wave height/normals on the client (`RunService.Heartbeat`, synced to `os.clock()`, LOD-culled beyond 150 studs).
- **Shoreline / Wall Contact Foam**: Along the perimeter where water touches walls or pillars, run a subtle narrow bright foam/meniscus strip (`1.0` to `2.0` studs wide, `Transparency = 0.45` to `0.65`, animated gentle swell) so the water visibly *meets* the architecture instead of intersecting like a sharp clipping plane!

### Layer 5: Upward Turquoise Bounce Lighting (`SurfaceLight` / `PointLight`)
- Place a grid of upward-facing `SurfaceLight`s (`Face = Enum.NormalId.Top`, `Angle = 120` to `160`, `Shadows = false`) just above `waterY`, tinted luminous aqua-turquoise (`RGB 55, 200, 235`), `Brightness = 1.2` to `2.4`, `Range = 45` to `80`.
- This casts unmistakable aquatic turquoise bounce light up the concrete walls and under overhanging platforms - selling the water pool even before the player looks straight down!

### Layer 6: Atmospheric Mist, Skylight Reflections & Ripples (`ParticleEmitter` + `Beam`)
- Faint low-lying water mist drifting just above the surface (`Rate = 4` to `8`, huge soft clouds `Size = 14` to `24`, `Transparency = 1 -> 0.88 -> 1`, `LightEmission = 0.25`).
- On player impact/fall into water: burst splash ring + expanding ripple decal + subtle mist plume (client-side, quality-gated).

---

## 3. The 6-Layer AAA Magma & Lava Stack (Volcanic Craters, Forges, Foundry Pits)

A flat orange `Neon` sheet looks terrible (blown-out flat yellow-white rectangle with zero texture, zero crust, zero scale). AAA magma combines **blinding molten fissures**, **dark cooling basalt crusts**, **layered heat haze**, and **dramatic upward firelight** - while staying strictly safe on hue when projects forbid blood-red hues!

### Color Safety Note (Blood-Free Lava Hue Discipline)
- If a project bans blood-red hues (e.g., hue `330` to `20` degrees at saturation `> 0.35`), calibrate ALL lava colors strictly in the **golden-amber to molten-tangerine band (Hue `26` to `50` degrees)**:
  - Hottest incandescent core: pale gold-yellow `RGB(255, 232, 120)` (Hue ~49 deg).
  - Primary molten magma: bright golden-orange `RGB(255, 168, 38)` (Hue ~36 deg).
  - Cooling crust rim / deep glow: rich amber-ochre `RGB(235, 122, 24)` (Hue ~28 deg).
  - Cooled basalt crust plates: charcoal-slate `RGB(34, 38, 46)` (cool neutral dark gray-blue so it contrasts gorgeously with the hot amber magma!).
- Visually this reads as **richer, hotter, more cinematic Pixar/AAA molten magma** than flat red lava AND passes every anti-gore pixel check with 0 violations!

### Layer 1: Incandescent Molten Bed (`y = lavaY - 2.0` studs)
- Glowing golden-amber foundation (`Color = RGB(255, 178, 48)`, `Material = Neon` with controlled luminance or `SmoothPlastic` + high-intensity local glow so `Bloom` fires softly without blowing out to pure white).
- Place subtle dark-amber radial gradient variation so the center of the pit burns hotter (pale gold-yellow) while the outer walls cool toward deep amber-orange.

### Layer 2: Dual Counter-Scrolling Magma Vein & Convection Layers (`y = lavaY - 0.8` and `y = lavaY - 0.2`)
- **Layer 2A**: Dark-veined magma crust texture (`StudsPerTile = 22` to `32`, `Transparency = 0.25` to `0.40`) drifting slowly `(+0.35, +0.20)` studs/s.
- **Layer 2B**: Bright incandescent crack/filament texture (`StudsPerTile = 16` to `24`, `Transparency = 0.35` to `0.50`) drifting counter-phase `(-0.22, +0.30)` studs/s, with subtle client-side sinusoidal brightness pulse (`0.85` to `1.15`, period `3.5s` to `5.5s`) simulating slow magmatic breathing.
- **Pro Mesh Upgrade**: Use a `MeshPart` with `SurfaceAppearance` + `EmissiveMaskContent` (white cracks, black cooled rock) + `EmissiveTint = RGB(255, 175, 45)` + `EmissiveStrength = 1.8` to `2.6`!

### Layer 3: Floating Cooled Basalt Crust Plates (`y = lavaY + 0.1` to `+0.9` studs)
- **THE #1 visual separator between amateur lava and AAA illustration lava!**
- Scatter 12 to 28 irregular dark polygonal/beveled basalt rock slabs (`RGB 36, 40, 48`, `Slate`/`Basalt` PBR with rough top `0.78`, `CanCollide = false`, `CastShadow = false`) floating across the molten lake, concentrated slightly denser near the pit walls and broken into dramatic islands near the center.
- Give each crust plate a thin **glowing molten rim/underside bevel** (`RGB 255, 160, 40`) so the lava visibly laps against the rock edges.
- Animate ultra-slow gentle client-side bobbing & yaw drift (`±0.18` studs vertical, `±1.2` deg tilt) - gated off on low graphics quality.

### Layer 4: Upward Magma Bounce Lighting & Wall Lava Veins (`SurfaceLight` + `PointLight`)
- **Primary Upward Wash**: Grid of upward-facing `SurfaceLight`s (`Face = Top`, `Color = RGB(255, 152, 38)`, `Brightness = 2.4` to `4.2`, `Range = 65` to `110`, `Shadows = false`) bathing the lower 40% to 60% of the blue-basalt pit walls in fierce warm golden-orange upwelling light!
- **Warm/Cool Contrast Magic**: Pairing cool deep-blue/slate basalt walls (`RGB 52, 68, 96`) above with warm golden-amber magma light washing upward from below creates instant AAA cinematic contrast!
- **Vertical Molten Seepage Veins (Optional Wall Detail)**: Narrow glowing amber fissure strips recessed into select wall crevices near the pit bottom + thin warm `Beam` shafts rising diagonally up the walls.

### Layer 5: Volumetric Heat Shafts & Overhead Skylight Rays (`Beam`)
- From the molten center (and/or glowing crater rim above), place soft angled `Beam` ribbons (`Color = RGB(255, 185, 72)`, `LightEmission = 0.85`, `Transparency = 1 -> 0.82 -> 1`, `FaceCamera = true`) grazing the faceted basalt columns.
- This recreates the dramatic volumetric heat rays seen in high-end concept art!

### Layer 6: Rising Embers, Ash & Heat Shimmer (`ParticleEmitter`)
- **Glowing Embers**: Tiny bright gold-orange sparks (`Size = 0.18` to `0.45`, `LightEmission = 1`, `Speed = 4` to `10` upward, `SpreadAngle = 25`, `Lifetime = 3` to `6s`, subtle drag/swirl, `Rate = 12` to `24` across the pit).
- **Subtle Heat Haze / Warm Steam**: Very faint wide warm-amber wisps (`Transparency = 1 -> 0.88 -> 1`, `Rate = 4` to `8`, rising lazily `2` to `4` studs/s) so the air above the lava feels scorching hot without obscuring the glowing lake below.
- Cut particle rates by 70% (or disable wisps) on low graphics tiers.
