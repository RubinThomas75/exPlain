"""Unit tests for the 3D biology body engine and MCP tool integration.

Uses a lightweight synthetic Atlas fixture so CI runs completely offline without
downloading ecorche.glb or requiring an OpenGL context.
"""

import json
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from engines.biology.atlas import Atlas, MeshEntry  # noqa: E402
from engines.biology.camera import (  # noqa: E402
    CameraPose,
    describe_view,
    frame_boxes,
    interpolate_pose,
    resolve_view_angles,
    verify_framing,
)
from engines.biology.renderer import _shot_state_arrays
from engines.biology.service import BiologyService  # noqa: E402
from engines.biology.spec import compile_timeline, steer_spec, validate_spec  # noqa: E402
from pipeline import mcp_server  # noqa: E402


def _make_entry(idx: int, name: str, layer: str, side: str, bmin: tuple, bmax: tuple) -> MeshEntry:
    mn = np.array(bmin, dtype=np.float32)
    mx = np.array(bmax, dtype=np.float32)
    c = (mn + mx) * 0.5
    return MeshEntry(
        node_index=idx,
        name=name,
        layer=layer,
        side=side,
        fma=f"FMA{idx}",
        tissue="bone" if layer == "skeleton" else "",
        group="",
        bbox_min=mn,
        bbox_max=mx,
        centroid=c,
        anchors={
            "center": c,
            "anterior": np.array([c[0], c[1], mx[2]], dtype=np.float32),
            "posterior": np.array([c[0], c[1], mn[2]], dtype=np.float32),
            "left": np.array([mx[0], c[1], c[2]], dtype=np.float32),
            "right": np.array([mn[0], c[1], c[2]], dtype=np.float32),
        },
    )


def _synthetic_atlas() -> Atlas:
    entries = [
        _make_entry(1, "Right calcaneal tendon", "superficial muscles", "right", (-0.098, 0.022, -0.055), (-0.041, 0.236, -0.024)),
        _make_entry(2, "Right calcaneus", "skeleton", "right", (-0.101, 0.010, -0.055), (-0.045, 0.059, 0.015)),
        _make_entry(3, "Lateral head of right gastrocnemius", "superficial muscles", "right", (-0.118, 0.211, -0.075), (-0.060, 0.503, 0.002)),
        _make_entry(4, "Medial head of right gastrocnemius", "superficial muscles", "right", (-0.075, 0.200, -0.067), (-0.021, 0.511, 0.014)),
        _make_entry(5, "Right soleus", "deep muscles", "right", (-0.116, 0.110, -0.048), (-0.034, 0.437, 0.013)),
        _make_entry(6, "Long head of right biceps brachii", "superficial muscles", "right", (-0.231, 1.072, -0.012), (-0.134, 1.419, 0.029)),
        _make_entry(7, "Short head of right biceps brachii", "superficial muscles", "right", (-0.213, 1.143, -0.004), (-0.135, 1.402, 0.031)),
        _make_entry(8, "Right brachialis", "superficial muscles", "right", (-0.233, 1.073, -0.020), (-0.176, 1.299, 0.008)),
        _make_entry(9, "Right humerus", "skeleton", "right", (-0.241, 1.108, -0.028), (-0.140, 1.415, 0.021)),
        _make_entry(10, "Right radius", "skeleton", "right", (-0.280, 0.884, -0.018), (-0.220, 1.113, 0.048)),
        _make_entry(11, "Right ulna", "skeleton", "right", (-0.247, 0.883, -0.034), (-0.197, 1.131, 0.044)),
        _make_entry(12, "Right tibia", "skeleton", "right", (-0.109, 0.072, -0.027), (-0.035, 0.452, 0.035)),
        _make_entry(13, "Right talus", "skeleton", "right", (-0.090, 0.047, -0.031), (-0.050, 0.081, 0.026)),
        _make_entry(14, "Skull", "skeleton", "midline", (-0.08, 1.52, -0.10), (0.08, 1.74, 0.11)),
    ]
    return Atlas(entries, atlas_id="ecorche")


class BiologyEngineTests(unittest.TestCase):
    def setUp(self):
        self.atlas = _synthetic_atlas()

    def test_studio_pose_tracks_camera_labels_and_arrows(self):
        raw = {"style": "studio", "shots": [{
            "camera": {"focus": "calcaneus"},
            "labels": [{"target": "calcaneus"}],
            "arrows": [{"from_target": "calcaneus", "to_target": "tibia"}],
        }]}
        spec = validate_spec(raw, self.atlas)
        original = self.atlas.resolve("calcaneus").centroid.copy()
        shot = compile_timeline(spec, self.atlas).shots[0]
        posed = shot.framing_targets[0].centroid
        self.assertLess(posed[0], original[0])
        self.assertAlmostEqual(shot.to_pose.target[0], posed[0], places=3)
        np.testing.assert_allclose(shot.labels[0]["resolved"].centroid, posed)
        np.testing.assert_allclose(shot.arrows[0]["from_resolved"].centroid, posed)
        np.testing.assert_allclose(self.atlas.resolve("calcaneus").centroid, original)

    def test_achilles_fibers_mirror_and_fade(self):
        from engines.biology.tendon import achilles_strands

        right, weights = achilles_strands("right")
        left, opposite = achilles_strands("left")
        np.testing.assert_allclose(left, right * [-1, 1, 1])
        np.testing.assert_array_equal(weights, opposite)
        self.assertLess(weights[:, 0].mean(), weights[:, 30].mean() * 0.01)
        self.assertLess(weights[:, -1].mean(), weights[:, 30].mean() * 0.01)
        self.assertGreater(np.ptp(right[:, 75, 0]), 2 * np.ptp(right[:, 30, 0]))

    def test_shared_body_visibility_and_steering(self):
        spec = validate_spec({"shots": [
            {"id": "body"},
            {"id": "arm", "camera": {"focus": "biceps", "keep_in_view": "elbow"},
             "reveal": ["biceps", "humerus"]},
            {"system": "muscular"},
            {"system": "skeletal"},
            {"system": "combined"},
        ]}, self.atlas)
        self.assertEqual(spec["style"], "particles")
        self.assertFalse(spec["show_title"] or spec["show_orientation"] or spec["show_captions"])
        timeline = compile_timeline(spec, self.atlas)
        def visible(shot):
            state, _ = _shot_state_arrays(shot, self.atlas)
            return set(np.flatnonzero(state[:, 2]))
        empty, arm, muscle, bone, both = map(visible, timeline.shots)
        self.assertEqual(empty, set())
        self.assertEqual(arm, {6, 7, 9})
        self.assertFalse(muscle & bone)
        self.assertEqual(muscle | bone, both)
        self.assertEqual(both, set(self.atlas.by_index))
        updated, _ = steer_spec(spec, {"shot_id": "arm", "reveal": ["humerus"]}, self.atlas)
        changed = compile_timeline(updated, self.atlas).shots[1]
        self.assertEqual(visible(changed), {9})
        self.assertEqual(changed.to_pose, timeline.shots[1].to_pose)

    def test_missing_side_and_invalid_reveals(self):
        with self.assertRaises(ValueError):
            self.atlas.resolve("left humerus")
        for shot in ({"system": "typo"}, {"reveal": "elbow"}, {"reveal": "missing"}):
            with self.assertRaises(ValueError):
                validate_spec({"shots": [shot]}, self.atlas)

    def test_legacy_and_followup_visibility(self):
        studio = validate_spec({"style": "studio", "shots": [{}]}, self.atlas)
        self.assertEqual(studio["system"], "selective")
        self.assertFalse(studio["show_orientation"])
        classic = validate_spec({"style": "classic", "shots": [{}]}, self.atlas)
        self.assertEqual(classic["system"], "combined")
        with tempfile.TemporaryDirectory() as tmp:
            service = BiologyService(root=Path(tmp))
            service._atlas_cache["ecorche"] = self.atlas
            first = service.bio_create_scene("body", "one", {"shots": [{"reveal": "biceps"}]})
            second = service.bio_create_scene("body", "two", {"shots": [{"reveal": "humerus"}]}, "one")
            self.assertEqual(first["end_camera"], second["start_camera"])
            saved = json.loads((Path(tmp) / "body/bio_scenes/two/v001/spec.json").read_text())
            previous = compile_timeline(saved["previous_shot"], self.atlas)
            state, _ = _shot_state_arrays(previous.shots[-1], self.atlas)
            self.assertEqual(set(np.flatnonzero(state[:, 2])), {6, 7})

    def test_alias_and_joint_landmark_resolution(self):
        achilles = self.atlas.resolve("achilles tendon", default_side="right")
        self.assertEqual(achilles.canonical_names, ["Right calcaneal tendon"])
        self.assertEqual(achilles.node_indices, [1])

        biceps = self.atlas.resolve("biceps", default_side="right")
        self.assertEqual(len(biceps.node_indices), 2)

        elbow = self.atlas.resolve("elbow", default_side="right")
        self.assertTrue(elbow.is_landmark)
        # Joint centroid should sit right around the distal humerus / proximal ulna junction (~1.12 m)
        self.assertAlmostEqual(float(elbow.centroid[1]), 1.1195, places=2)

    def test_camera_framing_and_keep_in_view_elbow(self):
        biceps = self.atlas.resolve("biceps brachii", default_side="right")
        elbow = self.atlas.resolve("elbow", default_side="right")

        az, el = resolve_view_angles("lateral", side="right")
        self.assertEqual(az, -90.0)
        self.assertEqual(describe_view(az, "right"), "LATERAL VIEW")

        pose = frame_boxes(
            [(biceps.bbox_min, biceps.bbox_max), (elbow.bbox_min, elbow.bbox_max)],
            azimuth_deg=az,
            elevation_deg=el,
        )
        check = verify_framing(
            pose,
            [
                ("biceps brachii", biceps.bbox_min, biceps.bbox_max),
                ("elbow", elbow.bbox_min, elbow.bbox_max),
            ],
        )
        self.assertTrue(check["all_in_frame"])

    def test_smooth_turn_from_posterior_to_anterior(self):
        back = CameraPose((-0.07, 0.12, -0.02), azimuth_deg=180.0, elevation_deg=5.0, distance=0.7)
        front = CameraPose((-0.18, 1.23, 0.01), azimuth_deg=0.0, elevation_deg=5.0, distance=1.05)
        mid = interpolate_pose(back, front, 0.5)
        # Midpoint should be halfway through the 180-degree orbit (either 270 or 90)
        self.assertAlmostEqual(abs(((mid.azimuth_deg + 180) % 360) - 180), 90.0, places=2)
        end = interpolate_pose(back, front, 1.0)
        self.assertAlmostEqual(end.azimuth_deg % 360.0, 0.0, places=3)

    def test_steering_slow_zoom_side_view_and_keep_elbow(self):
        spec = validate_spec(
            {
                "title": "Biceps Walkthrough",
                "side": "right",
                "shots": [
                    {
                        "id": "establish",
                        "duration_s": 4.0,
                        "transition_s": 0.0,
                        "camera": {"focus": ["full_body"], "view": "anterior"},
                    },
                    {
                        "id": "zoom_biceps",
                        "duration_s": 6.0,
                        "transition_s": 2.0,
                        "camera": {"focus": ["biceps brachii"], "view": "anterior"},
                        "highlights": [{"targets": ["biceps brachii"], "color": "primary"}],
                    },
                ],
            },
            atlas=self.atlas,
        )
        steered, notes = steer_spec(
            spec,
            [
                {"shot_id": "zoom_biceps", "view": "lateral"},
                {"shot_id": "zoom_biceps", "keep_in_view_add": ["elbow"]},
                {"shot_id": "zoom_biceps", "transition_scale": 2.0},
            ],
            atlas=self.atlas,
        )
        zoom = steered["shots"][1]
        self.assertEqual(zoom["camera"]["view"], "lateral")
        self.assertIn("elbow", zoom["camera"]["keep_in_view"])
        self.assertAlmostEqual(zoom["transition_s"], 4.0, places=2)
        self.assertGreaterEqual(len(notes), 3)

        tl = compile_timeline(steered, self.atlas)
        self.assertEqual(tl.shots[1].to_pose.azimuth_deg, -90.0)
        named_boxes = [(rt.query, rt.bbox_min, rt.bbox_max) for rt in tl.shots[1].framing_targets]
        self.assertTrue(verify_framing(tl.shots[1].to_pose, named_boxes)["all_in_frame"])

    def test_service_continuity_and_mcp_dispatch(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            bio = BiologyService(root=root)
            bio._atlas_cache["ecorche"] = self.atlas

            # Wire into mcp_server temporarily for end-to-end JSON-RPC dispatch test
            prev_root = mcp_server.SERVICE.root
            prev_bio = mcp_server._BIO_SERVICE
            mcp_server.SERVICE.root = root
            mcp_server._BIO_SERVICE = bio
            try:
                tools_resp = mcp_server.dispatch({"jsonrpc": "2.0", "id": 1, "method": "tools/list"})
                names = {t["name"] for t in tools_resp["result"]["tools"]}
                self.assertTrue(
                    {"bio_search_anatomy", "bio_create_scene", "bio_steer_scene", "bio_preview_keyframes", "bio_render_scene"}
                    <= names
                )

                # 1. Search anatomy via MCP
                search_resp = mcp_server.dispatch({
                    "jsonrpc": "2.0",
                    "id": 2,
                    "method": "tools/call",
                    "params": {"name": "bio_search_anatomy", "arguments": {"query": "achilles"}},
                })
                self.assertFalse(search_resp["result"]["isError"])
                search_data = json.loads(search_resp["result"]["content"][0]["text"])
                self.assertTrue(any(a["alias"] == "achilles tendon" for a in search_data["aliases"]))

                # 2. Create Achilles scene (ends on posterior ankle)
                ach_resp = mcp_server.dispatch({
                    "jsonrpc": "2.0",
                    "id": 3,
                    "method": "tools/call",
                    "params": {
                        "name": "bio_create_scene",
                        "arguments": {
                            "project_id": "muscular-lesson",
                            "scene_id": "achilles",
                            "spec": {
                                "title": "Achilles Tendon",
                                "side": "right",
                                "shots": [
                                    {"id": "full", "duration_s": 4.0, "camera": {"focus": ["full_body"], "view": "anterior"}},
                                    {"id": "ankle", "duration_s": 6.0, "transition_s": 2.0, "camera": {"focus": ["achilles tendon", "calcaneus"], "view": "posterior"}},
                                ],
                            },
                        },
                    },
                })
                self.assertFalse(ach_resp["result"]["isError"])
                ach_meta = json.loads(ach_resp["result"]["content"][0]["text"])
                self.assertEqual(ach_meta["end_camera"]["azimuth_deg"], 180.0)

                # 3. Follow-up Biceps scene continues seamlessly from Achilles end_camera
                bic_resp = mcp_server.dispatch({
                    "jsonrpc": "2.0",
                    "id": 4,
                    "method": "tools/call",
                    "params": {
                        "name": "bio_create_scene",
                        "arguments": {
                            "project_id": "muscular-lesson",
                            "scene_id": "biceps",
                            "continue_from": "achilles",
                            "spec": {
                                "title": "Biceps Brachii",
                                "shots": [
                                    {"id": "zoom_biceps", "duration_s": 6.0, "transition_s": 2.5, "camera": {"focus": ["biceps brachii"], "view": "anterior"}},
                                ],
                            },
                        },
                    },
                })
                self.assertFalse(bic_resp["result"]["isError"])
                bic_meta = json.loads(bic_resp["result"]["content"][0]["text"])
                self.assertEqual(bic_meta["start_camera"], ach_meta["end_camera"])
                self.assertEqual(bic_meta["end_camera"]["azimuth_deg"], 0.0)

                # 4. Steer Biceps scene via MCP
                steer_resp = mcp_server.dispatch({
                    "jsonrpc": "2.0",
                    "id": 5,
                    "method": "tools/call",
                    "params": {
                        "name": "bio_steer_scene",
                        "arguments": {
                            "project_id": "muscular-lesson",
                            "scene_id": "biceps",
                            "changes": [
                                {"shot_id": "zoom_biceps", "view": "lateral"},
                                {"shot_id": "zoom_biceps", "keep_in_view_add": ["elbow"]},
                                {"shot_id": "zoom_biceps", "transition_scale": 1.6},
                            ],
                        },
                    },
                })
                self.assertFalse(steer_resp["result"]["isError"])
                steer_meta = json.loads(steer_resp["result"]["content"][0]["text"])
                self.assertEqual(steer_meta["version"], 2)
                self.assertEqual(steer_meta["end_camera"]["azimuth_deg"], -90.0)
            finally:
                mcp_server.SERVICE.root = prev_root
                mcp_server._BIO_SERVICE = prev_bio


def _cached_ecorche_index() -> Path | None:
    from engines.biology.atlas import atlas_cache_dir

    index = atlas_cache_dir() / "ecorche.index.json"
    return index if index.exists() else None


@unittest.skipUnless(_cached_ecorche_index(), "ecorche atlas not cached locally")
class EcorcheAliasTests(unittest.TestCase):
    """Every alias must name real meshes; a typo silently highlights only part of a muscle."""

    @classmethod
    def setUpClass(cls):
        from engines.biology.atlas import load_atlas_index

        cls.atlas = load_atlas_index(download=False)

    def test_particle_rewind_and_mixed_reveal(self):
        self._check_rewind("particles")

    def test_studio_rewind_and_mixed_reveal(self):
        from engines.biology.atlas import atlas_cache_dir

        from engines.biology.skin import MORPHS

        if not all((atlas_cache_dir() / f).is_file() for f in ("makehuman-base.obj", *MORPHS)):
            self.skipTest("MakeHuman surface not cached locally")
        self._check_rewind("studio")

    def _check_rewind(self, style):
        from engines.biology.renderer import _renderer

        raw = json.loads((REPO / "examples/shared-body/scene.json").read_text())
        raw["style"] = style
        renderer = _renderer(raw, 480, 270)
        self.assertEqual(renderer.body.studio, style == "studio")
        self.addCleanup(renderer.close)
        timeline = compile_timeline(validate_spec(raw, renderer.atlas), renderer.atlas)
        states = [_shot_state_arrays(shot, renderer.atlas) for shot in timeline.shots]
        tendon, compare = timeline.shots[1:3]
        self.assertEqual(tendon.to_pose, compare.to_pose)
        first = renderer.render_frame_at(timeline, states, tendon.end_s - 0.1)
        both = renderer.render_frame_at(timeline, states, compare.end_s - 0.1)
        rewind = renderer.render_frame_at(timeline, states, tendon.end_s - 0.1)
        self.assertEqual(first.tobytes(), rewind.tobytes())
        self.assertNotEqual(first.tobytes(), both.tobytes())

    def test_every_alias_template_exists_in_atlas(self):
        from engines.biology.atlas import SIDE_ALIASES

        missing = []
        for alias, templates in SIDE_ALIASES.items():
            for side in ("left", "right"):
                for tmpl in templates:
                    name = tmpl.format(Side=side.capitalize(), side=side)
                    if name.lower() not in self.atlas.by_name:
                        missing.append(f"{alias}: {name}")
        self.assertEqual(missing, [])

    def test_everyday_muscle_names_resolve_to_all_parts(self):
        expected_counts = {
            "pectoralis major": 3,
            "deltoid": 3,
            "traps": 3,
            "rotator cuff": 4,
            "obliques": 2,
            "iliopsoas": 2,
            "hip flexors": 5,
            "erector spinae": 7,
            "forearm flexors": 6,
            "it band": 1,
        }
        for query, count in expected_counts.items():
            with self.subTest(query=query):
                self.assertEqual(len(self.atlas.resolve(query).canonical_names), count)


if __name__ == "__main__":
    unittest.main()
