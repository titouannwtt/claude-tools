#!/usr/bin/env python3
"""Deterministic visual-quality auditor for Roblox lighting and PBR configs.

Validates JSON lighting profiles and PBR material definitions against AAA
Roblox rendering physics, IBL, roughness, albedo, and performance guardrails.

Usage:
  audit_visual_config.py doctor
  audit_visual_config.py audit-lighting <profile.json>
  audit_visual_config.py audit-pbr <materials.json>
  audit_visual_config.py checklist [--category all|lighting|pbr|water-lava|volumetrics|coherence]

Exit codes:
  0  Pass (no blocking errors; warnings may still be listed)
  1  Blocking visual errors found
  2  Invalid CLI usage or unreadable input
"""

import argparse
import colorsys
import json
import sys
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
EXPECTED_REFERENCES = (
    "lighting-mastery.md",
    "pbr-materials-textures.md",
    "volumetrics-atmosphere-sky.md",
    "water-and-lava-aaa.md",
    "architecture-coherence-composition.md",
)

CHECKLISTS = {
    "lighting": [
        "LightingStyle = Realistic (Technology = Future) and GlobalShadows = true (except enclosed fall tubes).",
        "Ambient capped: <= 110 outdoor day, <= 130 dense local-light interior, <= 70 enclosed interior without sun, <= 90 night.",
        "Never raise Ambient to brighten dark spaces; use unshadowed color-matched bounce PointLight/SurfaceLight instead.",
        "EnvironmentDiffuseScale >= 0.75 (day) and EnvironmentSpecularScale >= 0.75 (except bare-metal blowout maps).",
        "ExposureCompensation within [-0.4, +0.6]; ColorCorrection Contrast in [0, 0.20], Saturation in [-0.05, 0.20].",
        "Bloom Threshold >= 1.2 so only emissives/highlights bloom; DepthOfField OFF during active gameplay.",
        "Indoor rooms fully sealed (no roof/clerestory gaps leaking outdoor sky probes).",
        "Warm vs cool color temperature contrast active; tight fixture ranges avoid muddy light overlap.",
    ],
    "pbr": [
        "All maps in a SurfaceAppearance/MaterialVariant share aspect ratio and stay <= 1024 px (512 px for minor props).",
        "ColorMap albedo stays within sRGB 30 to 235 (never pure 0 black or 255 white).",
        "NormalMap uses OpenGL (+Y green up) tangent-space convention.",
        "RoughnessMap has deliberate spatial variation (wet puddles 0.06-0.15, waxed wood 0.20-0.34, stone 0.38-0.58, matte 0.82-0.96).",
        "MetalnessMap is physically binary (0 dielectric, 255 conductor); forged iron/brass/steel hardware actually sets metal = 1.",
        "SurfaceAppearance precedence verified (overrides MaterialVariant and BasePart.Reflectance).",
        "MaterialPattern = Organic on large natural rock/sand/concrete; Regular on bricks/planks/tiles.",
        "Consistent texel density across adjacent surfaces; decal/trim overlays offset >= 0.02 studs against Z-fighting.",
    ],
    "volumetrics": [
        "Custom 6-face Sky cubemap matches scene mood; painted sun halo aligned within 5 degrees of ClockTime/Latitude.",
        "Sky bottom face tinted to ground/water/lava tone (never pure black).",
        "Atmosphere Density <= 0.42 (clear readability), zero khaki/olive tint (hue 50-90 deg with saturation > 0.10).",
        "No redundant Clouds object stacked over painted cumulus skyboxes.",
        "Volumetric godrays use soft-feathered Beam ribbons (FaceCamera = true, LightEmission 0.75-1.0, fade at both ends) + proximity fade.",
        "Horizon framed with multi-layer depth (midground fringe + impostor ring) with no exposed world edge.",
    ],
    "water-lava": [
        "Non-swimming death pits use the 6-layer custom stack (never Terrain Water where swimming breaks rules).",
        "Water stack: deep bed + glowing subsurface core + dual counter-scrolling caustics + reflective SmoothPlastic top + perimeter foam + upward turquoise SurfaceLight bounce + mist.",
        "Never use Glass material over translucent caustics/subsurface layers (Glass hides translucent children behind it).",
        "Lava stack: incandescent molten bed + dual counter-scrolling fissures/EmissiveMask + floating beveled dark basalt crust plates + upward amber SurfaceLight bounce + volumetric heat beams + rising ember particles.",
        "Lava hues calibrated in golden-amber band (26-50 deg) when project rules ban blood-red hues.",
    ],
    "coherence": [
        "Load paths believable: massive stone columns carry stone arches/rib vaults (never undersized wooden truss roofs).",
        "Cantilevers, balconies, and gantries have visible braces, corbels, piers, or roof cables.",
        "Every material junction has a transition piece (plinth, capital, cornice, baseboard, flange).",
        "Zero free-hanging pipe, duct, wire, or beam terminations.",
        "Avatar scale verified (3 studs/m, 5.5-stud character: stairs <= 1.2 studs, rails 3.2-3.8 studs, doors >= 5x8 studs).",
        "Homogeneous macro/meso/micro detail density (no rich mesh next to a bare flat primitive box).",
    ],
}


def rgb_to_hsv_deg(rgb):
    """Return (hue_deg, saturation, value) for an [r, g, b] list in 0..255."""
    r, g, b = [max(0.0, min(255.0, float(c))) / 255.0 for c in rgb]
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    return h * 360.0, s, v


def validate_rgb(value, field_name, errors):
    if not isinstance(value, (list, tuple)) or len(value) != 3:
        errors.append(f"{field_name} must be an [R, G, B] list of 3 numbers (0..255)")
        return None
    nums = []
    for c in value:
        if not isinstance(c, (int, float)) or c < 0 or c > 255:
            errors.append(f"{field_name} channel value {c!r} out of range 0..255")
            return None
        nums.append(float(c))
    return nums


def audit_lighting(data):
    """Audit a lighting profile dictionary and return structured findings."""
    errors = []
    warnings = []
    passed = []

    if not isinstance(data, dict):
        return {"status": "error", "errors": ["Root JSON value must be an object"], "warnings": [], "passed": []}

    scene_type = str(data.get("scene_type", "outdoor_day")).lower()
    valid_types = {"outdoor_day", "outdoor_night", "indoor_lit", "indoor_closed"}
    if scene_type not in valid_types:
        warnings.append(f"Unknown scene_type {scene_type!r}; defaulting checks to outdoor_day")
        scene_type = "outdoor_day"

    tech = str(data.get("technology", data.get("lighting_style", "Future"))).lower()
    if tech not in {"future", "realistic"}:
        errors.append(f"Lighting technology/style is {tech!r}; AAA requires 'Future' or 'Realistic'")
    else:
        passed.append(f"Lighting technology/style OK ({tech})")

    ambient = data.get("ambient")
    if ambient is not None:
        rgb = validate_rgb(ambient, "ambient", errors)
        if rgb is not None:
            max_ch = max(rgb)
            mean_ch = sum(rgb) / 3.0
            if scene_type == "outdoor_day" and max_ch > 110:
                errors.append(f"ambient channel max {max_ch:.0f} > 110 (outdoor day ceiling); use bounce lights instead")
            elif scene_type == "outdoor_night" and max_ch > 90:
                errors.append(f"ambient channel max {max_ch:.0f} > 90 (night ceiling)")
            elif scene_type == "indoor_lit" and max_ch > 130:
                errors.append(f"ambient channel max {max_ch:.0f} > 130 (lit interior ceiling)")
            elif scene_type == "indoor_closed" and mean_ch > 70:
                errors.append(f"ambient mean {mean_ch:.1f} > 70 (closed interior without sun ceiling)")
            else:
                passed.append(f"ambient within {scene_type} ceiling ({rgb})")

    env_diff = data.get("environment_diffuse_scale")
    if env_diff is not None:
        if scene_type == "outdoor_day" and float(env_diff) < 0.75:
            warnings.append(f"environment_diffuse_scale {env_diff} < 0.75 for outdoor_day (shadows may read harsh)")
        elif float(env_diff) < 0 or float(env_diff) > 1:
            errors.append(f"environment_diffuse_scale {env_diff} out of range 0..1")
        else:
            passed.append(f"environment_diffuse_scale OK ({env_diff})")

    env_spec = data.get("environment_specular_scale")
    if env_spec is not None:
        val = float(env_spec)
        if val < 0 or val > 1:
            errors.append(f"environment_specular_scale {val} out of range 0..1")
        elif val < 0.30:
            warnings.append(
                f"environment_specular_scale {val} < 0.30 suppresses metallic/wet reflections (raise unless bare metal blows out)"
            )
        else:
            passed.append(f"environment_specular_scale OK ({val})")

    exposure = data.get("exposure_compensation")
    if exposure is not None:
        val = float(exposure)
        if val < -0.4 or val > 0.6:
            errors.append(f"exposure_compensation {val} outside recommended AAA band [-0.4, +0.6]")
        else:
            passed.append(f"exposure_compensation OK ({val})")

    shadow_soft = data.get("shadow_softness")
    if shadow_soft is not None:
        val = float(shadow_soft)
        if val > 0.45:
            warnings.append(f"shadow_softness {val} > 0.45 blurs contact grounding (recommended 0.10..0.25)")
        elif val < 0 or val > 1:
            errors.append(f"shadow_softness {val} out of range 0..1")
        else:
            passed.append(f"shadow_softness OK ({val})")

    cc = data.get("color_correction")
    if isinstance(cc, dict):
        contrast = cc.get("contrast")
        if contrast is not None:
            val = float(contrast)
            if val < 0 or val > 0.25:
                errors.append(f"color_correction.contrast {val} outside AAA band [0, 0.25]")
            else:
                passed.append(f"color_correction.contrast OK ({val})")
        sat = cc.get("saturation")
        if sat is not None:
            val = float(sat)
            if val < -0.15 or val > 0.25:
                warnings.append(f"color_correction.saturation {val} outside balanced band [-0.15, 0.25]")
            else:
                passed.append(f"color_correction.saturation OK ({val})")

    bloom = data.get("bloom")
    if isinstance(bloom, dict):
        thresh = bloom.get("threshold")
        if thresh is not None and float(thresh) < 1.0:
            errors.append(f"bloom.threshold {thresh} < 1.0 causes diffuse walls to bloom/wash out (use >= 1.2)")
        elif thresh is not None:
            passed.append(f"bloom.threshold OK ({thresh})")
        intensity = bloom.get("intensity")
        if intensity is not None and float(intensity) > 0.55:
            warnings.append(f"bloom.intensity {intensity} > 0.55 risks milky glare (recommended 0.15..0.40)")

    if data.get("depth_of_field_gameplay") is True:
        errors.append("depth_of_field_gameplay is true; DepthOfField must stay OFF during active gameplay")

    atmo = data.get("atmosphere")
    if isinstance(atmo, dict):
        density = atmo.get("density")
        if density is not None and float(density) > 0.55:
            warnings.append(f"atmosphere.density {density} > 0.55 may obscure gameplay sightlines")
        atmo_color = atmo.get("color")
        if atmo_color is not None:
            rgb = validate_rgb(atmo_color, "atmosphere.color", errors)
            if rgb is not None:
                hue, sat, _ = rgb_to_hsv_deg(rgb)
                if 50.0 <= hue <= 90.0 and sat > 0.10:
                    errors.append(
                        f"atmosphere.color falls in khaki/olive zone (hue={hue:.1f} deg, sat={sat:.2f}); shift toward sky-blue or warm amber"
                    )
                else:
                    passed.append(f"atmosphere.color free of khaki/olive tint (hue={hue:.1f} deg)")

    local_lights = data.get("local_light_count")
    if scene_type in {"indoor_lit", "indoor_closed"} and local_lights is not None:
        if int(local_lights) < 6:
            errors.append(f"Indoor scene has only {local_lights} local lights (< 6 minimum for layered indoor hierarchy)")
        else:
            passed.append(f"Indoor local light count OK ({local_lights})")

    if scene_type in {"indoor_lit", "indoor_closed"} and data.get("indoor_shell_sealed") is False:
        errors.append("indoor_shell_sealed is false; unsealed roofs/walls leak outdoor sky reflections into Future indoor probes")

    if data.get("sun_halo_error_deg") is not None and float(data["sun_halo_error_deg"]) > 5.0:
        errors.append(f"Sky sun halo misalignment {data['sun_halo_error_deg']} deg > 5 deg limit")

    status = "fail" if errors else ("warn" if warnings else "pass")
    return {
        "status": status,
        "scene_type": scene_type,
        "errors": errors,
        "warnings": warnings,
        "passed": passed,
    }


def audit_pbr(data):
    """Audit a PBR material list/object and return structured findings."""
    errors = []
    warnings = []
    passed = []

    materials = data.get("materials") if isinstance(data, dict) else None
    if not isinstance(materials, list) or not materials:
        return {
            "status": "error",
            "errors": ["JSON must contain a non-empty 'materials' list"],
            "warnings": [],
            "passed": [],
        }

    for idx, mat in enumerate(materials):
        if not isinstance(mat, dict):
            errors.append(f"materials[{idx}] must be an object")
            continue
        name = str(mat.get("name", f"material_{idx}"))

        normal_fmt = str(mat.get("normal_format", "opengl")).lower()
        if normal_fmt not in {"opengl", "gl", "y-up", "none"}:
            errors.append(f"{name}: normal_format is {normal_fmt!r}; Roblox strictly requires OpenGL (+Y) normal maps")
        else:
            passed.append(f"{name}: normal format OK ({normal_fmt})")

        res = mat.get("resolution_px")
        if res is not None:
            res_int = int(res)
            if res_int > 2048:
                errors.append(f"{name}: resolution_px {res_int} exceeds 2048 px hard budget (prefer 1024 px world / 512 px props)")
            elif res_int > 1024:
                warnings.append(f"{name}: resolution_px {res_int} > 1024 px; reserve 2K only for hero focal meshes")
            else:
                passed.append(f"{name}: resolution_px OK ({res_int})")

        albedo = mat.get("albedo_rgb")
        if albedo is not None:
            rgb = validate_rgb(albedo, f"{name}.albedo_rgb", errors)
            if rgb is not None:
                lo, hi = min(rgb), max(rgb)
                if hi < 28:
                    errors.append(f"{name}: albedo_rgb {rgb} too dark (max < 28); crushes to pure black under PBR")
                elif lo > 240:
                    errors.append(f"{name}: albedo_rgb {rgb} too bright (min > 240); clips speculars and blows highlights")
                else:
                    passed.append(f"{name}: albedo physical range OK ({rgb})")

        rough_min = mat.get("roughness_min")
        rough_max = mat.get("roughness_max")
        if rough_min is not None and rough_max is not None:
            rmin, rmax = float(rough_min), float(rough_max)
            if rmin < 0 or rmax > 1 or rmin > rmax:
                errors.append(f"{name}: invalid roughness range [{rmin}, {rmax}]")
            elif (rmax - rmin) < 0.05 and mat.get("surface_role") != "emissive":
                warnings.append(
                    f"{name}: roughness spread {rmax - rmin:.2f} < 0.05 (flat uniform roughness reads like plastic/chalk)"
                )
            else:
                passed.append(f"{name}: roughness variation OK ([{rmin}, {rmax}])")

            if mat.get("surface_role") == "wet_floor" and rmin > 0.22:
                errors.append(f"{name}: wet_floor roughness_min {rmin} > 0.22 will read matte instead of wet/reflective")

        metal = mat.get("metalness")
        if metal is not None:
            mval = float(metal)
            if mval < 0 or mval > 1:
                errors.append(f"{name}: metalness {mval} out of range 0..1")
            elif mat.get("is_metal") is True and mval < 0.75:
                errors.append(f"{name}: is_metal=true but metalness={mval} < 0.75 (forged metal/steel reads as gray plastic)")
            elif 0.25 < mval < 0.75 and not mat.get("mixed_transition"):
                warnings.append(f"{name}: mid-gray metalness {mval} violates dielectric/conductor binary physics unless weathered transition")

        if mat.get("uses_surface_appearance") and mat.get("relies_on_part_reflectance"):
            errors.append(f"{name}: SurfaceAppearance overrides and ignores BasePart.Reflectance; drive shine via RoughnessMap")
        if mat.get("uses_material_variant") and mat.get("relies_on_part_reflectance"):
            errors.append(f"{name}: MaterialVariant overrides and ignores BasePart.Reflectance; drive shine via RoughnessMap")
        if mat.get("uses_glass_over_translucent"):
            errors.append(f"{name}: Roblox Glass hides translucent layers/caustics/particles behind it; use SmoothPlastic + Reflectance")

        if mat.get("forbid_blood_hue") and albedo is not None:
            rgb = validate_rgb(albedo, f"{name}.albedo_rgb", errors)
            if rgb is not None:
                hue, sat, _ = rgb_to_hsv_deg(rgb)
                if (hue >= 330.0 or hue <= 20.0) and sat > 0.35:
                    errors.append(
                        f"{name}: albedo falls in forbidden blood-red band (hue={hue:.1f} deg, sat={sat:.2f}); shift lava/warm tones to hue 26..50 deg"
                    )

    status = "fail" if errors else ("warn" if warnings else "pass")
    return {
        "status": status,
        "count": len(materials),
        "errors": errors,
        "warnings": warnings,
        "passed": passed,
    }


def cmd_doctor():
    ref_dir = SKILL_ROOT / "references"
    missing = [name for name in EXPECTED_REFERENCES if not (ref_dir / name).is_file()]
    skill_md = (SKILL_ROOT / "SKILL.md").is_file()
    ok = skill_md and not missing
    payload = {
        "status": "ok" if ok else "fail",
        "python": sys.version.split()[0],
        "skill_md": skill_md,
        "references_present": len(EXPECTED_REFERENCES) - len(missing),
        "references_missing": missing,
    }
    print(json.dumps(payload, indent=2))
    return 0 if ok else 1


def load_json_file(path_str):
    try:
        return json.loads(Path(path_str).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(json.dumps({"status": "error", "errors": [str(exc)]}, indent=2))
        sys.exit(2)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Audit Roblox AAA lighting and PBR configurations.")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("doctor", help="Check skill installation and reference files.")

    p_light = sub.add_parser("audit-lighting", help="Audit a JSON lighting profile.")
    p_light.add_argument("file", help="Path to lighting profile JSON.")

    p_pbr = sub.add_parser("audit-pbr", help="Audit a JSON PBR material specification.")
    p_pbr.add_argument("file", help="Path to PBR materials JSON.")

    p_check = sub.add_parser("checklist", help="Print AAA visual audit checklists.")
    p_check.add_argument(
        "--category",
        default="all",
        choices=["all", "lighting", "pbr", "volumetrics", "water-lava", "coherence"],
    )

    args = parser.parse_args(argv)
    if args.command == "doctor":
        return cmd_doctor()
    if args.command == "audit-lighting":
        result = audit_lighting(load_json_file(args.file))
        print(json.dumps(result, indent=2))
        return 1 if result["status"] in {"fail", "error"} else 0
    if args.command == "audit-pbr":
        result = audit_pbr(load_json_file(args.file))
        print(json.dumps(result, indent=2))
        return 1 if result["status"] in {"fail", "error"} else 0
    if args.command == "checklist":
        out = CHECKLISTS if args.category == "all" else {args.category: CHECKLISTS[args.category]}
        print(json.dumps(out, indent=2))
        return 0
    return 2


if __name__ == "__main__":
    sys.exit(main())
