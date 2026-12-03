import io
import json
import math
import unittest
from unittest.mock import patch

from explain import presentation_pipeline as pipeline, responses


def token(text, probability, alternatives=()):
    return {"token": text, "logprob": math.log(probability),
            "top_logprobs": [{"token": t, "logprob": math.log(p)} for t, p in ((text, probability), *alternatives)]}


class FakeResponse(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


class PipelineTests(unittest.TestCase):
    def test_option_probabilities_read_the_value_token(self):
        options = ["explainer", "recommendation", "brief"]
        split = [token('{"', 1), token("scene", 1), token('":"', 1),
                 token("expl", .9, [("brief", .07), ("recommend", .03)]), token('ainer"}', 1)]
        probabilities = pipeline.option_probabilities(split, "scene", options)
        self.assertAlmostEqual(probabilities["explainer"], .9)
        self.assertAlmostEqual(probabilities["brief"], .07)
        merged = [token('{"scene', 1), token('":"brief', .8, [('":"expl', .2)]), token('"}', 1)]
        self.assertAlmostEqual(pipeline.option_probabilities(merged, "scene", options)["brief"], .8,
                               msg="A token that carries the quote and value start still counts")
        self.assertEqual(pipeline.option_probabilities([token('{"other":"x"}', 1)], "scene", options), {})
        self.assertEqual(pipeline.option_probabilities([], "scene", options), {})

    def test_policy_trusts_only_a_confident_route(self):
        self.assertEqual(pipeline.choose_scenes("explainer", .9), ("explainer",))
        self.assertEqual(pipeline.choose_scenes("explainer", .6), ("explainer", "recommendation", "brief"))
        self.assertEqual(pipeline.choose_scenes(None, 0), ("explainer", "recommendation", "brief"))

    def test_respond_sends_shared_context_first_and_logs_usage_only(self):
        sent = {}
        reply = {"status": "completed", "usage": {"input_tokens": 120, "output_tokens": 9,
                                                   "input_tokens_details": {"cached_tokens": 64}},
                 "output": [{"content": [{"type": "output_text", "text": '{"scene":"brief"}',
                                          "logprobs": [token('{"scene":"brief"}', 1)]}]}]}

        def urlopen(request, timeout):
            sent.update(json.loads(request.data), timeout=timeout)
            return FakeResponse(json.dumps(reply).encode())
        with patch.object(responses.urllib.request, "urlopen", side_effect=urlopen), \
             patch("sys.stderr", new_callable=io.StringIO) as log:
            parsed, logprobs = responses.respond("key", "route", "router-model", "PRIVATE CONTEXT", "Pick one.",
                                                {"type": "object"}, "none", 20, 15, logprobs=True)
        self.assertEqual(parsed, {"scene": "brief"})
        self.assertEqual(len(logprobs), 1)
        self.assertEqual([item["role"] for item in sent["input"]], ["user", "developer"])
        self.assertEqual(sent["input"][0]["content"], "PRIVATE CONTEXT")
        self.assertEqual(sent["text"]["format"]["strict"], True)
        self.assertEqual((sent["store"], sent["top_logprobs"], sent["timeout"]), (False, 5, 15))
        entry = json.loads(log.getvalue().split(" ", 1)[1])
        self.assertEqual((entry["stage"], entry["input_tokens"], entry["cached_tokens"]), ("route", 120, 64))
        self.assertNotIn("PRIVATE", log.getvalue())

    def test_respond_rejects_missing_key_and_incomplete_output(self):
        with self.assertRaises(RuntimeError):
            responses.respond(None, "plan", "m", "c", "i", {}, "low", 10, 5)
        incomplete = FakeResponse(json.dumps({"status": "incomplete", "output": []}).encode())
        with patch.object(responses.urllib.request, "urlopen", return_value=incomplete), \
             patch("sys.stderr", new_callable=io.StringIO):
            with self.assertRaises(ValueError):
                responses.respond("key", "plan", "m", "c", "i", {}, "low", 10, 5)


if __name__ == "__main__":
    unittest.main()
