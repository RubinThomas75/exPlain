# Anatomy shot library

Open the image and JSON for the shot you need. Each example is an editable studio scene. Most include a short lead-in so you can see how the camera reaches the reference. The target frame is 0.1 seconds before the end, at 1920 × 1080. Use the [review workflow](../domains/biology.md) to adapt a shot.

| Scene | Render | Direction |
| --- | --- | --- |
| [Establish the shared body](entrance.json) | [![Establish the shared body](entrance.png)](entrance.png) | Orient the viewer before a posterior leg reveal. Leave space around the head, fingertips and feet. Keep the surface dark and granular. No solid anatomy should compete with the silhouette. |
| [Locate the Achilles tendon](achilles.json) | [![Locate the Achilles tendon](achilles.png)](achilles.png) | Move from the whole body to the heel. Keep the heel and calf in view as the camera settles. The warm fibers should fan into the calf and soften at the heel. Check for sharp cutoffs. |
| [Compare tendon and bone](achilles-fibula.json) | [![Compare tendon and bone](achilles-fibula.png)](achilles-fibula.png) | Add the fibula while holding the Achilles in place. The foot and tendon stay registered throughout the reveal. Read the gray shaft separately from the warm fibers. Both should stay inside the leg. |
| [Add skeletal context](skeletal.json) | [![Add skeletal context](skeletal.png)](skeletal.png) | Show surrounding bones while the fibula remains prominent. The fibula stays brighter than the surrounding skeleton. Check both ankles for bones protruding through the skin and avoid a distracting far leg. |
| [Return to the full body](reorient.json) | [![Return to the full body](reorient.png)](reorient.png) | Pull back and turn between regions. The leg fades as the camera pulls back. Watch for a sudden cut or an isolated floating bone. Let the whole body settle before moving to the arm. |
| [Reveal the biceps](biceps.json) | [![Reveal the biceps](biceps.png)](biceps.png) | Locate the muscle between shoulder and elbow. Include both attachment regions and leave the elbow visible. The fibers should follow the arm. The shoulder and torso should recede behind the muscle. |
| [Reveal the bone underneath](humerus.json) | [![Reveal the bone underneath](humerus.png)](humerus.png) | Trade a muscle for the underlying humerus without moving the camera. Compare the shoulder and elbow positions before and after the change. The bone should stay inside the silhouette throughout the handoff. |
| [Adapt the reveal to the left thigh](quadriceps.json) | [![Adapt the reveal to the left thigh](quadriceps.png)](quadriceps.png) | Move from a front view to the left quadriceps. Keep the knee visible and the muscle inside the thigh silhouette. Check that the hand and the opposite leg do not overlap the muscle. |

## Reproduce a frame

From the repo root, run `python3 -m engines.biology.cli scene skills/explain/references/anatomy/achilles-fibula.json --keyframes-only` for a preview. Run `python3 -m engines.biology.references --check` to render the full catalog at its specified resolution and compare pixels with the stored PNGs. Minor platform differences can affect exact comparisons.

## Add a shot

Give the scene a stable ID. Save its spec as `<id>.json` here, put the target shot last and add the ID, target shot ID, use case, tags and visual checks to [catalog.json](catalog.json). Run `python3 -m engines.biology.references` to refresh the PNGs. Inspect changed images against the previous version and update this index before committing. Keep intentional design changes separate from routine scene variations.

## Credits

These illustrations adapt [Ecorche](https://github.com/Charleeh/ecorche) by Charleeh, with BodyParts3D and Z-Anatomy, under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The renders use a fitted CC0 [MakeHuman](https://github.com/makehumancommunity/makehuman) surface, a modified pose, particles, selective shading and illustrative fibers. The rendered reference images are provided under CC BY-SA 4.0.
