# exPlain evals

Six narrated explanations, two for each domain. The prompts are in [prompts.json](prompts.json). The scoring lines are in [rubric.md](rubric.md).

| Id | Domain | Prompt |
| --- | --- | --- |
| `dna` | biology | What DNA is |
| `neuron` | biology | How a neuron fires |
| `harmonic` | math | The harmonic series, and why it diverges |
| `derivative` | math | Why the derivative of x squared is 2x |
| `https` | software | How HTTPS works |
| `hashmap` | software | How a hash map works |

`baseline/` was authored from the skill before the motion and design pass: smoothstep fades, a locked camera, and the same top-left title and footnote on every beat. `improved/` was authored from the updated skill. Both are pure functions of time.

The [judge prompt](judge/prompt.md) is the one used on the owner's samples. [results/2026-12-05-owner-samples.md](results/2026-12-05-owner-samples.md) is that review. Later runs live in `results/` as `<date>-<label>.md`. The 2026-12-06 baseline and improved writes are [results/2026-12-06-baseline.md](results/2026-12-06-baseline.md) and [results/2026-12-06-improved.md](results/2026-12-06-improved.md). [judge/run_judge.py](judge/run_judge.py) sends a video to Gemini when `GEMINI_API_KEY` or `GOOGLE_API_KEY` is set, and otherwise writes a contact sheet and frames. It is optional and is not part of CI.

From the repository root, with Kokoro weights downloaded:

```sh
python3 evals/export_set.py baseline /tmp/explain-evals/baseline
python3 evals/export_set.py improved /tmp/explain-evals/improved
```

Each export writes an MP4, a preview HTML, and a contact sheet. `python3 -m explain.video_domains` checks every storyboard first.
