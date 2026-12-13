"""Offline reference discovery and an optional real-atlas visual review loop."""

import base64
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from PIL import Image

from engines.biology.atlas import atlas_cache_dir
from engines.biology.references import get_reference, list_references, review_times
from engines.biology.service import BiologyService
from engines.biology.spec import validate_spec
from pipeline import mcp_server
from pipeline.errors import PipelineError


def call(tool, **arguments):
    response = mcp_server.dispatch(
        {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "tools/call",
            "params": {"name": tool, "arguments": arguments},
        }
    )["result"]
    if response["isError"]:
        raise PipelineError(response["content"][0]["text"])
    text, *images = response["content"]
    return json.loads(text["text"]), [
        base64.b64decode(i["data"], validate=True) for i in images
    ]


class AnatomyReferences(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        for change in (
            patch.object(mcp_server.SERVICE, "root", root),
            patch.object(mcp_server, "_BIO_SERVICE", BiologyService(root=root)),
        ):
            change.start()
            self.addCleanup(change.stop)

    def test_discovery_without_rendering(self):
        with patch.object(BiologyService, "_atlas", side_effect=AssertionError):
            data, images = call("bio_list_references", query="ACHILLES fibula")
            self.assertFalse(images)
            self.assertEqual([e["id"] for e in data["references"]], ["achilles-fibula"])
            self.assertEqual(list_references("doesnotexist")["references"], [])
            with self.assertRaises(PipelineError):
                call("bio_get_reference", reference_id="../secret")
            ids = [e["id"] for e in list_references()["references"]]
            self.assertEqual(len(ids), len(set(ids)))
            self.assertTrue(
                {"entrance", "achilles", "achilles-fibula", "biceps", "skeletal"}
                <= set(ids)
            )
            for key in ids:
                ref, images = call("bio_get_reference", reference_id=key)
                self.assertEqual(images, [Path(ref["image"]).read_bytes()])
                with Image.open(ref["image"]) as image:
                    self.assertEqual(image.size, (ref["width"], ref["height"]))
                    image.verify()
                spec = validate_spec(ref["spec"])
                self.assertEqual(spec["style"], "studio")
                self.assertEqual(spec["shots"][-1]["id"], ref["shot_id"])
                self.assertTrue(ref["checks"])

    def test_review_timing_for_short_hold(self):
        from types import SimpleNamespace

        shot = SimpleNamespace(start_s=1.0, end_s=1.25, transition_s=0.23)
        times = review_times(shot)
        self.assertTrue(1.23 < times[-1] < shot.end_s)
        self.assertEqual(times, sorted(set(times)))
        shot.transition_s = 0
        self.assertEqual(review_times(shot), [1.15])

    def test_review_then_steer(self):
        from engines.biology.skin import MORPHS

        if not all(
            (atlas_cache_dir() / name).is_file()
            for name in [
                "ecorche.glb",
                "ecorche.index.json",
                "makehuman-base.obj",
                *MORPHS,
            ]
        ):
            self.skipTest("studio assets are not cached")
        ref = get_reference("achilles-fibula")
        ids = {"project_id": "reference-test", "scene_id": "leg"}
        spec = ref["spec"]
        cam = spec["shots"][-1]["camera"]
        original_padding = cam["padding"]
        cam["padding"] = 0.72
        first, _ = call("bio_create_scene", **ids, spec=spec)
        self.assertEqual(first["preflight"]["next_action"], "steer")
        review = dict(
            **ids,
            review_shot=ref["shot_id"],
            reference_id=ref["id"],
            width=ref["width"],
            height=ref["height"],
        )
        with self.assertRaises(PipelineError):
            call("bio_preview_keyframes", **review, timestamps=[0.2])
        before, _ = call("bio_preview_keyframes", **review, version=first["version"])
        self.assertFalse(before["settled_in_frame"])
        next_version, _ = call(
            "bio_steer_scene",
            **ids,
            base_version=first["version"],
            changes={"shot_id": ref["shot_id"], "padding": original_padding},
        )
        self.assertEqual(next_version["preflight"]["next_action"], "render")
        cam["padding"] = original_padding + 0.2
        novel, _ = call("bio_create_scene", project_id=ids["project_id"], scene_id="novel", spec=spec)
        self.assertEqual(novel["preflight"]["next_action"], "preview_once")
        after, images = call(
            "bio_preview_keyframes", **review, version=next_version["version"]
        )
        self.assertTrue(after["settled_in_frame"])
        self.assertEqual(len(after["keyframes"]), 4)
        self.assertEqual(
            after["image_order"], ["reference", "contact_sheet", "settled"]
        )
        self.assertEqual(after["version"], 2)
        self.assertEqual(after["keyframes"][-1]["t"], ref["timestamp_s"])
        self.assertEqual(images[1], Path(after["contact_sheet"]).read_bytes())
        # Allow small cross-platform floating point differences in the checked-in render.
        from io import BytesIO

        from PIL import ImageChops, ImageStat

        with Image.open(BytesIO(images[0])) as a, Image.open(BytesIO(images[2])) as b:
            self.assertLess(max(ImageStat.Stat(ImageChops.difference(a, b)).mean), 1)
