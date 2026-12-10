# Per-scene review

Watch this one scene in motion. It is part of an exPlain video answering "{QUESTION}".
Scene id: {SCENE_ID}. Version: {VERSION}.
Purpose: {PURPOSE}.
Narration: {NARRATION}.

The target style is 3Blue1Brown: a locked camera, crisp vectors, Computer Modern, and the manim palette on black. {DOMAIN_NOTE}

Score only what you can see in this scene. Then list concrete fixes. Each fix names the scene id, the version, the problem, the change to make, and the rubric criterion it serves (smoothness, elegance, creativity, clarity, narration sync, visual design, camera stability, line crispness, resemblance to 3Blue1Brown, or correctness).

Return JSON in a json fence:

```json
{
  "scene_id": "{SCENE_ID}",
  "version": {VERSION},
  "scores": {"smoothness": 1, "clarity": 1, "narration_sync": 1, "camera_stability": 1, "line_crispness": 1, "resemblance_3b1b": 1},
  "fixes": [
    {"scene_id": "{SCENE_ID}", "version": {VERSION}, "problem": "", "change": "", "criterion": "clarity"}
  ]
}
```

A fix a builder cannot apply from the sentence alone does not count. Say which object moves, where, and when.
