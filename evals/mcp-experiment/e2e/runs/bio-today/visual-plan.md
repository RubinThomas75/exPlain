# Visual plan

Plan: `one-crossing`. One locked frame for the whole film. Camera is `lockedCamera()` at the center of the 1280×720 stage. No pan, no zoom, no drift. The scale change the eye needs is a shift of emphasis inside that frame, not a camera move.

Palette is `manim` on `#000000`. Computer Modern. Oxygen in the crowd is blue `#58C4DD`. The one molecule we follow turns yellow `#FFFF00` when its crossing starts. The red cell’s rim moves from maroon `#C55F73` to red `#FC6255` as that molecule enters. Hemoglobin is green `#83C167`. Its four irons are gold `#F0AC5F`. The wall is white heads and grey tails. Partial-pressure numerals are the same blue as the oxygen; 104 is full opacity and 40 is drawn lighter, so the gap is the same hue at two strengths.

The stage, in world pixels, never moves:

- Air sac, left: a large open arc from about (150, 150) through (430, 360) to (150, 580). Label “alveolus” sits in the sac.
- Shared wall: one vertical bilayer centered at x = 600, from y = 150 to y = 570. It is the `membraneBilayer` component, turned upright. No channel, no pore, no pump protein.
- Capillary, right of the wall: open black, label “blood.”
- Red cell: a biconcave disc centered near (980, 390), width about 230, height about 130. No nucleus. Hemoglobin is an ellipse inside the disc, with four gold sites.

A seeded crowd (`scatterHomes` + `brownianField`, seed 10440) occupies the air sac the whole time, radius small enough that the locked wall does not appear to shake. Fewer dots occupy the plasma. A couple of those plasma dots are the dissolved remainder and never enter the cell. Dots also exist that drift back toward the air, so the crossing is net, not a parade.

Time is slowed. A small “Slow” note appears once, with the license line, and both stay. The license reads that the wall is magnified and not to scale, that one dot stands in for net drift, and that hemoglobin’s shape is schematic. There is no scale bar: a 200 μm sac and a 0.5 μm wall cannot share one honest ruler in this frame.

## What changes

**Beat 1, arrival.** Composition `pictureOnly`. The sac arc draws on by stroke. The wall’s heads and tails draw on just after it. Blue dots fade in staggered, already wandering. The word “alveolus” writes in the sac. The red cell is only a dim rim, so the blood side exists before it is the subject. Nothing is highlighted yet.

**Beat 2, the push.** Composition `topCenter`. The numeral 104 writes on the air side as that number is spoken, then 40 writes on the blood side, lighter. During “wander both ways,” a few blue dots are in the middle of crossing in each direction. On “Nothing pumps them,” a short red arrow draws on pointing into the blood, then unsweeps and is gone. The crowd never stops. That erasure is the visual counter to suction. No arrow remains.

**Beat 3, the thin wall.** Composition `leftColumn`. The sac and the cell dim. The wall stays bright. Three short labels write beside it, top to bottom, staggered: “air-sac cell,” “basement,” “capillary cell.” A callout “~0.5 μm” sits on the wall. The license line and the “Slow” line fade in and stay. The dots keep crossing that hairline, which is the counter to a thick slab: there is no slab on screen.

**Beat 4, into the cell.** Composition `rightRail`. One air-side dot turns yellow and is the molecule we follow. It moves from the sac, across the wall, through the plasma, and into the disc. The disc’s rim eases from maroon to red as the dot enters. Two blue dots remain outside the disc; the word “dissolved” writes next to them and stays small. Inside the disc, no second shape appears where a nucleus would be. The yellow dot does not head for a mouth. It simply arrives in the interior.

**Beat 5, the bind.** Composition `bottomCenter`. The green hemoglobin ellipse draws inside the disc (border, then fill). Four gold sites appear, staggered. The yellow dot eases onto one site and holds there. A readout “1 of 4,” driven by the same 0-to-1 value as the dot’s arrival, counts the filled site. “~98%” writes in the hemoglobin’s green beside the disc. The dissolved pair stays unbound outside. The hold after the bind is part of the beat, not a cut.

**Beat 6, the path.** Composition `pictureOnly`. The four places light in spoken order and then dim back to one picture: alveolus, wall, blood, hemoglobin. Each light is a brief brighten of that object, eased, back to the resting picture before the next word. The yellow dot stays on its site. The crowd is still wandering. A short bottom line writes once: “air, alveolus, across, hemoglobin.” No new diagram.

## Motion rules used

Every position, opacity, and stroke is a function of the timeline time, the storyboard, and seed 10440. Appearances use `smooth`. The wall and the disc use a stroke reveal. Labels use a write. The crowd uses `brownianField`. The followed molecule’s crossing is a point along a fixed polyline, eased; the last approach uses `bindingPose` onto a site coordinate. `bindValue` ties the “1 of 4” readout to that approach. No `Math.random`, no `Date.now`, no `spring`, no `idle`, no `cameraDrift`. No graph, so no hand-drawn curve.
