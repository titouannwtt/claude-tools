import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
SCRIPT = SKILL_DIR / "scripts" / "audit_visual_config.py"
sys.path.insert(0, str(SKILL_DIR / "scripts"))

import audit_visual_config as audit  # noqa: E402


class TestAuditVisualConfig(unittest.TestCase):
    def test_doctor_green(self):
        proc = subprocess.run([sys.executable, str(SCRIPT), "doctor"], capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        data = json.loads(proc.stdout)
        self.assertEqual(data["status"], "ok")
        self.assertEqual(data["references_missing"], [])

    def test_lighting_good_outdoor_profile(self):
        profile = {
            "scene_type": "outdoor_day",
            "technology": "Future",
            "ambient": [68, 78, 98],
            "environment_diffuse_scale": 0.95,
            "environment_specular_scale": 0.90,
            "exposure_compensation": 0.05,
            "shadow_softness": 0.18,
            "color_correction": {"contrast": 0.10, "saturation": 0.14},
            "bloom": {"threshold": 1.6, "intensity": 0.25},
            "atmosphere": {"density": 0.28, "color": [185, 215, 245]},
            "sun_halo_error_deg": 2.1,
        }
        res = audit.audit_lighting(profile)
        self.assertEqual(res["status"], "pass")
        self.assertEqual(res["errors"], [])

    def test_lighting_rejects_high_ambient_khaki_and_unsealed_indoor(self):
        profile = {
            "scene_type": "indoor_closed",
            "technology": "Voxel",
            "ambient": [140, 140, 140],
            "exposure_compensation": 1.1,
            "bloom": {"threshold": 0.8},
            "depth_of_field_gameplay": True,
            "atmosphere": {"color": [180, 195, 110]},
            "local_light_count": 2,
            "indoor_shell_sealed": False,
        }
        res = audit.audit_lighting(profile)
        self.assertEqual(res["status"], "fail")
        joined = "\n".join(res["errors"])
        self.assertIn("Future", joined)
        self.assertIn("ambient mean", joined)
        self.assertIn("exposure_compensation", joined)
        self.assertIn("bloom.threshold", joined)
        self.assertIn("DepthOfField", joined)
        self.assertIn("khaki/olive", joined)
        self.assertIn("local lights", joined)
        self.assertIn("indoor_shell_sealed", joined)

    def test_pbr_good_materials(self):
        spec = {
            "materials": [
                {
                    "name": "bunker_wet_concrete",
                    "surface_role": "wet_floor",
                    "normal_format": "opengl",
                    "resolution_px": 1024,
                    "albedo_rgb": [88, 94, 102],
                    "roughness_min": 0.08,
                    "roughness_max": 0.52,
                    "metalness": 0.0,
                    "uses_material_variant": True,
                },
                {
                    "name": "lava_amber_core",
                    "surface_role": "emissive",
                    "normal_format": "opengl",
                    "resolution_px": 1024,
                    "albedo_rgb": [235, 152, 42],
                    "roughness_min": 0.30,
                    "roughness_max": 0.30,
                    "metalness": 0.0,
                    "forbid_blood_hue": True,
                },
            ]
        }
        res = audit.audit_pbr(spec)
        self.assertEqual(res["status"], "pass")
        self.assertEqual(res["errors"], [])

    def test_pbr_catches_directx_metal_glass_reflectance_and_blood_hue(self):
        spec = {
            "materials": [
                {
                    "name": "broken_iron_puddle",
                    "surface_role": "wet_floor",
                    "normal_format": "directx",
                    "resolution_px": 4096,
                    "albedo_rgb": [210, 28, 32],
                    "roughness_min": 0.55,
                    "roughness_max": 0.58,
                    "is_metal": True,
                    "metalness": 0.0,
                    "uses_surface_appearance": True,
                    "relies_on_part_reflectance": True,
                    "uses_glass_over_translucent": True,
                    "forbid_blood_hue": True,
                }
            ]
        }
        res = audit.audit_pbr(spec)
        self.assertEqual(res["status"], "fail")
        joined = "\n".join(res["errors"])
        self.assertIn("OpenGL", joined)
        self.assertIn("2048", joined)
        self.assertIn("wet_floor", joined)
        self.assertIn("is_metal", joined)
        self.assertIn("SurfaceAppearance", joined)
        self.assertIn("Glass", joined)
        self.assertIn("blood-red", joined)

    def test_cli_exit_codes_and_checklist(self):
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as tmp:
            json.dump({"scene_type": "outdoor_day", "technology": "Future", "ambient": [70, 80, 95]}, tmp)
            tmp_path = tmp.name
        try:
            proc = subprocess.run([sys.executable, str(SCRIPT), "audit-lighting", tmp_path], capture_output=True, text=True)
            self.assertEqual(proc.returncode, 0)
        finally:
            Path(tmp_path).unlink(missing_ok=True)

        proc_missing = subprocess.run([sys.executable, str(SCRIPT), "audit-lighting", "/nonexistent.json"], capture_output=True, text=True)
        self.assertEqual(proc_missing.returncode, 2)

        proc_cl = subprocess.run([sys.executable, str(SCRIPT), "checklist", "--category", "water-lava"], capture_output=True, text=True)
        self.assertEqual(proc_cl.returncode, 0)
        data = json.loads(proc_cl.stdout)
        self.assertIn("water-lava", data)
        self.assertGreaterEqual(len(data["water-lava"]), 4)


if __name__ == "__main__":
    unittest.main()
