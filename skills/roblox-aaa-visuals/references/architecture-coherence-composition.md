# Roblox Architectural Coherence, Scale & Composition (AAA Reference)

Technical and artistic checklist for ensuring every Roblox map looks structurally believable, properly scaled, homogeneously detailed, and visually memorable - eliminating the "amateur Roblox kitbash" look.

## 1. Structural Load-Path & Proportion Rules (Credibility First)

Before tweaking a single light or texture, inspect the **structural logic** of every building, arena, hall, and ruin. Players subconsciously feel when architecture violates gravity or proportion:

1. **Supports Must Match What They Carry**:
   - **Massive stone columns / clustered gothic piers** (diameter `>= 4` to `8` studs) exist to carry heavy masonry thrust: **stone pointed arches, transverse ribs (arcs-doubleaux), diagonal rib vaults (croisees d'ogives), stone keystones, and vaulted stone webs (voutains)** - NEVER a thin, tiny wooden truss roof perched on top of cathedral columns!
   - **Timber trusses / wooden beams** belong on proportionate timber posts, brick pilasters, or stone corbelled wall brackets (like a western saloon or barn).
   - **Steel I-beams & industrial girders** belong on bolted steel stanchions, concrete piers with steel baseplates, or reinforced concrete collars.
2. **Never Leave Unexplained Cantilevers or Floating Volumes**:
   - Any balcony, catwalk, bridge, platform, or gantry extending >3 studs from a wall requires visible structural support: angled knee braces, stone corbels, steel struts, suspension cables anchored to roof trusses, or concrete brackets.
3. **Transition Pieces (No Raw Box-Into-Box Intersections - and NEVER Cylinder "Boudins")**:
   - Every vertical-to-horizontal junction needs a real architectural transitional molding:
     - Column meeting floor -> **plinth / molded base**.
     - Column meeting arch/ceiling -> **capital + abacus + springer stone**.
     - Wall meeting floor -> **flat/stepped baseboard / wainscoting / beveled curb** (must break cleanly at every doorway threshold, never crossing an open door!).
     - Wall meeting top/ledge/parapet -> **stepped or chamfered architectural coping stone / cornice / frieze / beam pocket**.
     - Pipe/cable entering wall -> **flange / collar / junction box**.
   - **STRICT ANTI-PATTERN - NO CYLINDER "BOUDINS" (SAUSAGE-TUBE BORDERS)**: Never convert rectangular wall tops, ledges, parapets, curbs, baseboards, trim moldings, or platform edges into `PartType.Cylinder` tubes to chase an "anti-box" metric or fake rounded bevels! Round cylinders glued onto straight masonry/concrete/stone walls read immediately as cheap amateur rubber tubes ("boudins") and destroy AAA architectural credibility. Reserve `Cylinder` primitives strictly for genuinely cylindrical objects (columns, handrails, pipes, shafts, lamps), and build all architectural wall/ledge/curb/parapet borders from clean stepped/chamfered architectural copings or sculpted Blender `MeshPart` moldings.
4. **Termination Rule for Conduits, Pipes & Beams**:
   - Every pipe, vent duct, wire, cable, chain, or rail must start and terminate cleanly inside a wall, machine housing, floor manifold, truss, or another conduit - NEVER hanging cut off in mid-air.
5. **Sealed Interior Shells**:
   - Clerestory windows, stained glass, skylights, and roof bays must either open onto a coherent exterior sky/backdrop OR sit inside sealed framed recesses with glowing backing - NEVER pitch-black floating void gaps peeking behind roof trusses (which also breaks Roblox Indoor Dynamic Environment Maps!).

## 2. Roblox Scale Calibration (Human / Avatar Ergonomics)

- **Conversion**: `~3 studs = 1 meter` (`1 stud ≈ 0.33 m`). Standard Roblox avatar height ≈ `5.5 studs` (`~1.8 m`).
- **Standard architectural clearances**:
  - Walkable doorway / corridor: `>= 5` studs wide x `>= 8` studs tall (gameplay clearance `>= 4 x 6.5` studs, ceiling clearance `>= 7` studs).
  - Comfortable stair riser: `0.6` to `1.1` studs (never `> 1.2` studs per step); ramp angle `<= 35` degrees.
  - Guardrail / balustrade height: `3.2` to `3.8` studs (waist-to-chest height on a 5.5-stud avatar; never knee-high or head-high).
  - Table height: `2.4` to `2.8` studs; chair seat: `1.5` to `1.7` studs; wall sconce / torch mount: `7` to `10` studs.
- **Anti-Giantism / Anti-Dollhouse Check**: Always drop a 5.5-stud reference mannequin into every room, corridor, and balcony before finalizing proportions.

## 3. Macro / Meso / Micro Detail Homogeneity

The #1 tell of an unfinished map is **detail contrast**: a gorgeous high-poly Blender prop sitting next to a bare, sharp-edged 90-degree flat concrete cube.

- **Macro (Silhouettes & Large Massing, 20 to 200 studs)**:
  - Break rectangular boxes with bevels, curved walls, stepped terraces, arches, domes, and multi-level sightlines.
  - Give every map 1 unmistakable **Hero Landmark** visible from spawn and overview cameras.
- **Meso (Architectural Rhythm, 2 to 20 studs)**:
  - Repeating structural bays (buttresses, pilasters, recessed wall arcades, structural ribs, window mullions, coffered ceilings, ceiling girders, floor trim borders).
  - Never leave a flat wall stretch longer than `16` to `20` studs completely bare without a pilaster, panel seam, pipe run, mural frame, or recess.
- **Micro (Tactile Craft, 0.05 to 2 studs)**:
  - Beveled edges (`0.02` to `0.05` stud chamfer on readable >30 deg corners), bolt heads, rivets, bracket flanges, floor drain grates, light switch boxes, skirting boards, subtle wear/grime at floor contact lines.

## 3 bis. Smooth Curved Geometry & Anti-Facet Rule (Blender + Luau)

Nothing betrays a cheap amateur build faster than a round arch, vault, dome, pipe, or cylinder approximated as a chunky polygon or a succession of slightly tilted flat rectangles:

1. **Blender Generators (Zero Low-Poly Faceted Curves)**:
   - Round pipes, columns, finials, arches, domes, and curved trims MUST use **`>= 20` to `24` radial/curve segments** (hero arches/domes `>= 24` to `32`), NEVER `6`, `8`, or `10` segments (except intentional hexagonal bolt heads).
   - Curved Bezier/POLY tubes MUST set `bevel_resolution >= 4` (never `0`, which creates a square 4-sided pipe!).
   - Enable smooth shading (`use_smooth = True`) with weighted/auto normals (`30` to `45` deg) and subtle bevels so specular highlights wrap cleanly across curved profiles.
2. **Procedural Luau Curves (Arches, Vaults, Barrel Ceilings, Tympanums)**:
   - Never fake a curved vault or gothic arch with 2 to 4 straight cylinders or 12 to 16 flat tilted `Block` planks!
   - Sample true parametric curves (circular arcs or quadratic/cubic Bezier curves with tangent continuity at springers) with dense smooth steps: `>= 12` segments per full pointed arch (`6` per half-arch with slight vertex overlap to hide joints), `>= 32` to `36` staves on large barrel vaults (`WedgePart` or `MeshPart` staves rather than sharp `Block` planks), and smooth curved tympanum slices.

## 3 ter. Parsimonious Grounded Catalog Asset Dressing (Micro-Details & Cover)

When a project maintains a library of QA-approved 3D catalog assets (crates, barrels, lockers, benches, planters, tools, sconces, rubble, helmets, vases, etc.), use them **with restraint and architectural intent**:

1. **Zero Random or Floating Streetlamps / Fixtures**:
   - Never scatter streetlamps randomly across courtyards, balconies, or open walkways with arbitrary rotations (`45 * i`).
   - Every lamp must sit on an architectural axis (flanking a basin, doorway, staircase foot, or parapet pier), grounded cleanly on a base/curb, with an appropriate height for the space (never a shrunken outdoor streetlamp crammed under a low indoor balcony!).
2. **Purposeful Micro-Detail Clusters (Parsimony Over Clutter)**:
   - Group props into small, believable functional vignettes tucked naturally against wall alcoves, storage bays, pillar bases, and consoles (e.g., a wooden pallet + 2 angled crates + 1 drum in a workshop niche; a helmet resting on a bunker control console beside folded gear by a locker).
   - Keep central circulation lanes, sightlines, spawn views, and camera corridors 100% clear.
3. **Optional Complementary Cover & Climbable Props**:
   - Where gameplay allows and without denaturing the arena's identity or blocking bot navigation, sturdy catalog props (crate stacks, low walls, stone plinths, benches) can double as readable crouch-cover or climbable micro-terrain, always backed by matching clean primitive collision hulls (zero invisible walls, zero penetrable solid-looking props).

## 4. Composition, Sightlines & Visual Hierarchy

- **3-Second Read**: From spawn and main combat/play vantage points, the player must instantly read: (1) where it is safe to walk, (2) where hazards/deaths are, (3) where the focal landmark and key routes lead.
- **3-Plane Depth (Foreground / Midground / Background)**:
  - Frame views with foreground silhouettes (archways, columns, railings), crisp midground gameplay geometry, and atmospheric background depth (horizon rings, distant mountains/ocean, skylights, deep shafts).
- **Color Budget (60 / 30 / 10 Rule)**:
  - 60% calm structural neutral/base palette (stone, concrete, timber, sand).
  - 30% secondary architectural accent (patinated bronze, steel blue, warm brass, terracotta-free ochre).
  - 10% high-contrast focal/gameplay accents (reserved strictly for interactive objects, hazards, pads, and hero lighting - never pollute the gameplay danger color across the walls!).

## 5. Performance & Multi-Tier Scaling (60 FPS AAA Discipline)

- **Scene Triangle Budget**: Target `<= 1.0M` to `1.5M` triangles in the heaviest desktop viewport (`QualityLevel.Level21`); keep individual modular meshes `<= 10,000` triangles.
- **Instancing & Modular Batching**: Reuse identical `MeshPart` AssetIds across repeated ribs, arches, columns, rivets, and railings so Roblox GPU-instances them in minimal draw calls.
- **Collision Discipline**: Set decorative architectural meshes (vaults, arches, beams, trims, clutter) to `CanCollide = false`, `CanQuery = false`, `CanTouch = false`. Keep gameplay collision in clean invisible primitive hulls (`Block`/`Wedge`/`Cylinder`) that strictly match visible solid surfaces (never invisible walls blocking visible gaps!).
- **Streaming & Quality Tiers**:
  - Use `RenderFidelity.Performance` on distant/foliage meshes; `Automatic` or `Precise` only on close-up hero silhouettes where LOD pop would be jarring.
  - Gate heavy particle rates, animated grass (`Terrain.Decoration`), volumetric godray beams, and wave bone updates behind client graphics quality checks so mobile maintains smooth frame pacing.

## 6. Architectural Coherence Audit Template (Per Map)

When auditing any map, score and report these 6 concrete dimensions with screenshot evidence:
1. **Structural Load-Path**: Do columns, arches, roofs, balconies, and hanging fixtures obey believable physics and proportion?
2. **Enclosure & Voids**: Are ceilings, clerestories, windows, horizons, and pit bottoms cleanly finished (no accidental black voids or world-edge cutoffs)?
3. **Material & Texel Homogeneity**: Do adjacent surfaces share compatible detail density, PBR roughness response, and scale?
4. **Liquid / Hazard Credibility**: Do water, lava, or void pits read with multi-layer depth, movement, and matching bounce light?
5. **Lighting & Contrast**: Are shadows grounded (`Ambient` capped), crushed blacks `< 3%`, blown highlights `< 1%`, and warm/cool temperatures intentional?
6. **Gameplay Fidelity**: Do all visual upgrades preserve exact gameplay hitboxes, sightlines, danger-color readability, and 60 FPS budgets?
